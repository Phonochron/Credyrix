"""Fetch only the two pinned Credyrix release assets for hosted inference."""

from hashlib import sha256
from http.client import HTTPException, HTTPSConnection
from urllib.parse import urlsplit

API_HOST = "api.github.com"
ASSET_PATH = "/repos/Phonochron/Credyrix/releases/assets/"
CDN_HOSTS = {"release-assets.githubusercontent.com", "objects.githubusercontent.com"}
FREEZE_SHA256 = "7e0d41c443cc18abbcbccac1ecf888326f96ee5369bf743e32b0df48c32be4c9"


def request_asset(host, path, headers, size, allow_redirect=False):
    connection = HTTPSConnection(host, timeout=8)
    try:
        connection.request("GET", path, headers=headers)
        with connection.getresponse() as response:
            if allow_redirect and response.status == 302:
                location = urlsplit(response.getheader("Location", ""))
                if (
                    location.scheme != "https"
                    or location.hostname not in CDN_HOSTS
                    or location.port not in (None, 443)
                    or location.username is not None
                    or location.password is not None
                ):
                    raise ValueError("Unexpected artifact redirect.")
                target = location.path + (
                    f"?{location.query}" if location.query else ""
                )
                return request_asset(location.hostname, target, {}, size)
            if response.status != 200:
                raise ValueError("Artifact download failed.")
            return response.read(size + 1)
    finally:
        connection.close()


def release_asset(asset_id, token, size, expected_hash):
    if not asset_id.isascii() or not asset_id.isdecimal() or len(asset_id) > 20:
        raise ValueError("Invalid GitHub asset ID.")
    try:
        content = request_asset(
            API_HOST,
            ASSET_PATH + asset_id,
            {
                "Authorization": f"Bearer {token}",
                "Accept": "application/octet-stream",
                "User-Agent": "Credyrix",
            },
            size,
            allow_redirect=True,
        )
    except (OSError, HTTPException, ValueError):
        raise ValueError("Approved artifact is unavailable.") from None
    if len(content) != size or sha256(content).hexdigest() != expected_hash:
        raise ValueError("Downloaded artifact failed verification.")
    return content
