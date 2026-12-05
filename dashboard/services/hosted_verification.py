"""On-demand, non-sensitive deployment checks."""

import re
import subprocess
from platform import python_version
from time import perf_counter

from credyrix.config import PROJECT_ROOT
from credyrix.models.inference import predict_probability
from dashboard.services.data_provider import read_transaction
from dashboard.services.model_service import SCENARIOS, scenario, trusted_model

REFERENCES = (0.04084612, 0.63404238)


def checkout_commit():
    if not (PROJECT_ROOT / ".git").exists():
        return None
    try:
        commit = subprocess.run(
            ["git", "rev-parse", "--verify", "HEAD"],
            cwd=PROJECT_ROOT,
            capture_output=True,
            text=True,
            check=True,
            timeout=3,
        ).stdout.strip()
    except (OSError, subprocess.SubprocessError):
        return None
    return commit if re.fullmatch(r"[0-9a-f]{40}", commit) else None


def verify_hosted():
    start = perf_counter()
    with read_transaction() as conn:
        runtime_role, can_read, can_write = conn.exec_driver_sql(
            "SELECT current_user = 'credyrix_runtime', "
            "has_table_privilege('core.uci_clients', 'SELECT'), "
            "has_table_privilege('core.uci_clients', 'UPDATE')"
        ).one()
        tls = bool(conn.connection.driver_connection.pgconn.ssl_in_use)
    database_ms = round((perf_counter() - start) * 1000)
    model = trusted_model()
    probabilities = tuple(
        float(predict_probability(model, scenario(name, 120_000))[0])
        for name in SCENARIOS
    )
    return {
        "python": python_version(),
        "checkout_commit": checkout_commit(),
        "runtime_role": bool(runtime_role),
        "can_read": bool(can_read),
        "can_write": bool(can_write),
        "tls": tls,
        "database_ms": database_ms,
        "probabilities": probabilities,
        "model_matches": all(
            abs(actual - expected) <= 1e-6
            for actual, expected in zip(probabilities, REFERENCES, strict=True)
        ),
    }
