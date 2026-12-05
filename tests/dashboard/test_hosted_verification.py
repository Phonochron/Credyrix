"""Ensure hosted checks use the reference scenarios and report unsafe permissions."""

from contextlib import contextmanager
from types import SimpleNamespace

from dashboard.services import hosted_verification


def test_hosted_checks_use_fixed_scenarios(monkeypatch):
    class Connection:
        connection = SimpleNamespace(
            driver_connection=SimpleNamespace(pgconn=SimpleNamespace(ssl_in_use=True))
        )

        def exec_driver_sql(self, query):
            return SimpleNamespace(one=lambda: (True, True, False))

    @contextmanager
    def transaction():
        yield Connection()

    monkeypatch.setattr(hosted_verification, "read_transaction", transaction)
    monkeypatch.setattr(hosted_verification, "trusted_model", lambda: object())
    inputs = []

    def predict(model, data):
        inputs.append(data)
        return [hosted_verification.REFERENCES[len(inputs) - 1]]

    monkeypatch.setattr(hosted_verification, "predict_probability", predict)
    result = hosted_verification.verify_hosted()
    assert result["model_matches"] and result["tls"] and result["runtime_role"]
    assert result["can_read"] and not result["can_write"]
    assert all(frame.iloc[0]["credit_limit_ntd"] == 120_000 for frame in inputs)


def test_checkout_commit_handles_missing_git(monkeypatch, tmp_path):
    monkeypatch.setattr(hosted_verification, "PROJECT_ROOT", tmp_path)
    assert hosted_verification.checkout_commit() is None
