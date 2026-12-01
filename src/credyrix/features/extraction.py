"""Extract one UCI client per row and freeze the stratified split."""

import hashlib
import json

import pandas as pd
from sklearn.model_selection import train_test_split

from credyrix.config import PROJECT_ROOT
from credyrix.features.engineering import RAW, validate_raw
from credyrix.ingestion.profiles import select_profile
from credyrix.ingestion.source import inventory
from credyrix.ingestion.uci import MONTHS, load

PROFILE = "uci_public_demo"
TARGET = "default_payment_next_month"
DEMOGRAPHICS = ["sex_code", "age_years", "education_code", "marriage_code"]


def extract(connection, profile=PROFILE, root=PROJECT_ROOT):
    if profile != PROFILE:
        raise ValueError("Model extraction accepts only uci_public_demo")
    config = select_profile(profile, root)
    manifest = root / config["output"] / "manifest.json"
    policy = json.loads((root / "configs/publication_allowlist.json").read_text())
    digest = inventory(manifest)["sha256"]
    if digest != policy["artifact_sha256"][manifest.relative_to(root).as_posix()]:
        raise ValueError("Public modeling manifest checksum mismatch")
    committed = connection.exec_driver_sql("""
        SELECT manifest_sha256 FROM audit.etl_runs WHERE status = 'committed'
           AND profile = 'uci_public_demo' ORDER BY ended_at DESC, run_id DESC LIMIT 1
    """).scalar_one()
    if digest != committed:
        raise ValueError("PostgreSQL snapshot differs from the pinned UCI manifest")

    clients = pd.read_sql_query(
        """
        SELECT c.*, o.default_payment_next_month
        FROM core.uci_clients c LEFT JOIN core.uci_outcomes o USING (client_id)
        ORDER BY client_id
    """,
        connection,
    ).set_index("client_id", verify_integrity=True)
    month = pd.read_sql_query(
        """
        SELECT client_id, to_char(month, 'YYYY-MM') AS month,
               repayment_status_code, bill_ntd, paid_ntd
        FROM core.uci_monthly_history ORDER BY client_id, month
    """,
        connection,
    )
    if (
        set(month.month) != set(MONTHS)
        or len(month) != len(clients) * len(MONTHS)
        or not month.client_id.isin(clients.index).all()
        or month.duplicated(["client_id", "month"]).any()
    ):
        raise ValueError("Unexpected monthly population, time scope or grain")
    history = month.rename(columns={"repayment_status_code": "repayment_status"}).pivot(
        index="client_id", columns="month"
    )
    history.columns = [f"{name}_{period}" for name, period in history.columns]
    joined = clients.join(history, validate="one_to_one")
    expected = load(root, config).set_index("client_id").loc[:, joined.columns]
    pd.testing.assert_frame_equal(
        joined, expected, check_dtype=False, check_index_type=False
    )
    raw = joined.loc[:, RAW]
    validate_raw(raw)
    target = joined[TARGET]
    if not target.isin([0, 1]).all():
        raise ValueError("Incomplete or nonbinary UCI outcomes")
    return raw, target.astype(int), joined[DEMOGRAPHICS], digest


def split(target, seed=42):
    if target.index.has_duplicates or not target.isin([0, 1]).all():
        raise ValueError("Split requires unique clients with binary labels")
    labels = target.sort_index()
    development, test = train_test_split(
        labels, test_size=round(len(labels) * 0.15), random_state=seed, stratify=labels
    )
    train, validation = train_test_split(
        development,
        test_size=round(len(labels) * 0.15),
        random_state=seed,
        stratify=development,
    )
    result = {
        name: y.sort_index().index
        for name, y in (("train", train), ("validation", validation), ("test", test))
    }
    if sum(len(x) for x in result.values()) != len(
        set().union(*result.values())
    ) or len(labels) != sum(map(len, result.values())):
        raise ValueError("Model split failed disjoint population accounting")
    return result


def split_summary(groups, target):
    return {
        name: {
            "rows": len(index),
            "positives": int(target.loc[index].sum()),
            "negatives": len(index) - int(target.loc[index].sum()),
            "id_sha256": hashlib.sha256(",".join(map(str, index)).encode()).hexdigest(),
        }
        for name, index in groups.items()
    }
