"""Verify bounded authenticated asset retrieval without a network."""

from hashlib import sha256
from io import BytesIO

import pytest

from dashboard.services import model_assets


class Response(BytesIO):
    def __init__(self, status, body=b"", location=""):
        super().__init__(body)
        self.status = status
        self.location = location

    def getheader(self, name, default):
        return self.location if name == "Location" else default


def test_redirect_does_not_forward_the_repository_token(monkeypatch):
    requests = []
    responses = iter(
        [
            Response(302, location="https://release-assets.githubusercontent.com/file"),
            Response(200, b"approved"),
        ]
    )

    class HTTPS:
        def __init__(self, host, timeout):
            self.host = host
            assert timeout == 8

        def request(self, method, path, headers):
            requests.append((self.host, path, headers))

        def getresponse(self):
            return next(responses)

        def close(self):
            pass

    monkeypatch.setattr(model_assets, "HTTPSConnection", HTTPS)
    payload = b"approved"
    assert (
        model_assets.release_asset(
            "123", "fixture", len(payload), sha256(payload).hexdigest()
        )
        == payload
    )
    assert requests[0][0] == model_assets.API_HOST
    assert requests[0][2]["Authorization"] == "Bearer fixture"
    assert requests[1] == ("release-assets.githubusercontent.com", "/file", {})


@pytest.mark.parametrize("payload", [b"wrong", b"oversized"])
def test_wrong_size_or_digest_is_rejected(monkeypatch, payload):
    monkeypatch.setattr(model_assets, "request_asset", lambda *a, **kw: payload)
    with pytest.raises(ValueError, match="verification"):
        model_assets.release_asset("123", "fixture", 5, sha256(b"valid").hexdigest())


def test_invalid_asset_id_cannot_reach_network(monkeypatch):
    monkeypatch.setattr(
        model_assets, "request_asset", lambda *a, **kw: pytest.fail("Network called")
    )
    with pytest.raises(ValueError, match="asset ID"):
        model_assets.release_asset("123/other", "fixture", 5, "unused")


@pytest.mark.parametrize("status", [401, 403, 404])
def test_private_release_access_failure_is_actionable_and_safe(monkeypatch, status):
    class HTTPS:
        def __init__(self, host, timeout):
            pass

        def request(self, method, path, headers):
            pass

        def getresponse(self):
            return Response(status)

        def close(self):
            pass

    monkeypatch.setattr(model_assets, "HTTPSConnection", HTTPS)
    with pytest.raises(model_assets.ModelAssetError) as caught:
        model_assets.release_asset("123", "secret-fixture", 5, "unused")
    assert "repository access" in str(caught.value)
    assert f"HTTP {status}" in str(caught.value)
    assert "secret-fixture" not in str(caught.value)
