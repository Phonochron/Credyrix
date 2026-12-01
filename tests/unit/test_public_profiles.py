import json
from pathlib import Path

import pandas as pd
import pytest

from credyrix.ingestion.profiles import select_profile
from credyrix.ingestion.uci import SOURCE_COLUMNS, monthly_history, normalize
from credyrix.reporting.publication import check_publication
from credyrix.transformation.synthetic import generate, validate

ROOT = Path(__file__).resolve().parents[2]


def test_profile_isolation():
    public = select_profile("uci_public_demo", ROOT)
    assert public["input"].startswith("data/raw/uci_public_demo/")
    assert public["output"].startswith("data/processed/uci_public_demo")
    registry = json.loads((ROOT / "configs/dataset_profiles.json").read_text())
    expected = "suspended" if "home_credit_research" in registry else "Unknown"
    with pytest.raises(ValueError, match=expected):
        select_profile("home_credit_research", ROOT)
    with pytest.raises(ValueError, match="Unknown"):
        select_profile("unknown", ROOT)


def test_uci_schema_and_month_order():
    source = pd.DataFrame([[1] * len(SOURCE_COLUMNS)], columns=SOURCE_COLUMNS)
    source["X12"] = -10
    source["X17"] = 123
    history = monthly_history(normalize(source)).set_index("month")
    assert len(history) == 6
    assert history.bill_ntd["2005-09"] == -10
    assert history.bill_ntd["2005-04"] == 123
    with pytest.raises(ValueError, match="columns"):
        normalize(source.drop(columns="Y"))
    with pytest.raises(ValueError, match="binary"):
        normalize(source.assign(Y=2))
    with pytest.raises(ValueError, match="positive and unique"):
        normalize(pd.concat([source, source]))


def test_synthetic_repeatability_and_invariants():
    outputs = generate(350)
    for first, second in zip(outputs, generate(350), strict=True):
        pd.testing.assert_frame_equal(first, second)
        assert first.dataset_origin.eq("original_synthetic").all()
    loans, schedules, payments = outputs
    assert loans.principal_cents.sum() == schedules.due_cents.sum()
    assert len(payments) <= len(schedules)
    with pytest.raises(ValueError, match="Inconsistent"):
        validate(loans, schedules, payments.iloc[:1].assign(loan_id=1000))
    with pytest.raises(ValueError, match="Inconsistent"):
        validate(loans, schedules, payments.assign(paid_cents=-1))
    with pytest.raises(ValueError, match="Inconsistent"):
        validate(
            loans, schedules, payments.assign(paid_on=pd.Timestamp("2020-01-01").date())
        )


@pytest.mark.parametrize(
    "path",
    [
        "data/raw/application_train.csv",
        "notebooks/02b_relational_integrity_investigation.ipynb",
        "artifacts/metrics/dataset_audit.json",
        "docs/DATA_DICTIONARY.md",
        "data/processed/uci_public_demo/application_train.csv",
    ],
)
def test_restricted_publication_is_denied(path):
    with pytest.raises(ValueError, match="not allowed"):
        check_publication([path], ROOT)


def test_publication_requires_attribution_and_pinned_data(tmp_path):
    policy = json.loads((ROOT / "configs/publication_allowlist.json").read_text())
    data = "data/raw/uci_public_demo/credit_cards.csv"
    attribution = "docs/DATA_LICENSES.md"
    for name in (data, attribution, "configs/publication_allowlist.json"):
        path = tmp_path / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("fixture", encoding="utf-8")
    (tmp_path / "configs/publication_allowlist.json").write_text(json.dumps(policy))
    with pytest.raises(ValueError, match="attribution"):
        check_publication([data], tmp_path)
    with pytest.raises(ValueError, match="checksum"):
        check_publication([attribution, data], tmp_path)
    assert check_publication([attribution], tmp_path) == [attribution]
