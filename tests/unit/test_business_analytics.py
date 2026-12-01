from datetime import date

import pandas as pd
import pytest

from credyrix.analytics.lending import lending_metrics
from credyrix.analytics.portfolio import (
    distribution,
    payment_behavior,
    portfolio,
    ratio,
    segments,
)
from credyrix.analytics.statistics import geometric_mean_ratio, rate_difference


def test_denominators_missingness_and_boundaries():
    clients = pd.DataFrame(
        {
            "credit_limit_ntd": [99_999, 100_000, 249_999, 250_000],
            "outcome": [1, None, 0, 0],
            "positive_months": [2, 1, 0, 0],
            "status_months": [6, 5, 6, 6],
            "mean_utilization_proxy": [0.2, None, 0.3, 0.4],
        }
    )
    months = pd.DataFrame(
        {
            "bill_ntd": [1, None],
            "paid_ntd": [None, 0],
            "repayment_status_code": [1, None],
            "paid_to_prior_bill_proxy": [None, 0.5],
        }
    )
    result = portfolio(clients, months)
    assert result["observed_default_share"] == 1 / 3
    assert result["label_coverage"] == 3 / 4
    assert result["missing_monthly_values"] == dict.fromkeys(
        ["bill_ntd", "paid_ntd", "repayment_status_code"], 1
    )
    bands = segments(clients)
    limits = bands.loc[bands.dimension.eq("credit_limit_ntd")].set_index("segment")
    assert limits.loc["100k-<250k", "clients"] == 2
    assert limits.loc[">=250k", "clients"] == 1
    assert bands.loc[bands.segment.eq("unknown"), "ci_high"].isna().all()
    assert ratio(0, 0) is None
    assert distribution(pd.Series([None]))["median"] is None


def test_monthly_grain_and_contiguous_transitions():
    months = pd.DataFrame(
        {
            "month": ["2005-04", "2005-04", "2005-05"],
            "repayment_status_code": [2, None, 1],
            "prior_contiguous_status": [None, None, 2],
            "bill_ntd": [-3, 3, 5],
            "paid_ntd": [0, 2, 1],
            "utilization_proxy": [-0.3, 0.3, 0.5],
            "paid_to_prior_bill_proxy": [None, None, None],
        }
    )
    monthly, transitions = payment_behavior(months)
    assert monthly.iloc[0].positive_status_share == 1.0
    assert monthly.iloc[0].rows == 2 and monthly.iloc[0].known_status == 1
    assert monthly.eligible_paid_bill_rows.sum() == 0
    assert transitions.pairs.tolist() == [1]


def test_synthetic_partial_cutoff_and_multiple_allocations():
    january = date(2024, 1, 1)
    cutoff = date(2024, 9, 30)
    loans = pd.DataFrame({"loan_id": [1], "originated": [january]})
    schedules = pd.DataFrame(
        [
            (1, 1, date(2024, 9, 1), 100),
            (1, 2, date(2024, 9, 2), 100),
            (1, 3, cutoff, 100),
            (1, 4, date(2024, 10, 1), 100),
        ],
        columns=["loan_id", "number", "due", "due_cents"],
    )
    payments = pd.DataFrame(
        [
            (1, 1, date(2024, 8, 31), 40),
            (1, 1, date(2024, 9, 1), 65),
            (1, 2, date(2024, 9, 3), 20),
            (1, 2, date(2024, 10, 1), 80),
            (1, 4, cutoff, 50),
        ],
        columns=["loan_id", "number", "paid_on", "paid_cents"],
    )
    result = lending_metrics(loans, schedules, payments, cutoff)
    assert result["gross_collected_cents"] == 175
    assert result["credited_due_cents"] == 120
    assert result["credited_future_cents"] == 50
    assert result["excess_cents"] == 5
    assert result["collection_rate"] == 0.4
    assert result["on_time_rate"] == pytest.approx(1 / 3)
    assert result["overdue_schedules"] == 1
    assert result["overdue_remaining_due_cents"] == 80
    assert result["max_days_past_due"] == 28
    empty = lending_metrics(loans, schedules, payments, january)
    assert empty["collection_rate"] is empty["on_time_rate"] is None
    with pytest.raises(ValueError, match="allocation"):
        lending_metrics(loans, schedules, payments.assign(number=10), cutoff)


def test_statistical_effects_from_known_inputs():
    contrast = rate_difference(
        pd.Series([1] * 15 + [0] * 5), pd.Series([1] * 5 + [0] * 15)
    )
    assert contrast["effect"] == pytest.approx(50)
    assert contrast["ci_low"] < 50 < contrast["ci_high"]
    assert contrast["p_value"] < 0.01
    with pytest.raises(ValueError, match="at least five"):
        rate_difference(pd.Series([1, 0]), pd.Series([1, 0]))
    effect = geometric_mean_ratio(pd.Series([2, 4, 8, 16]), pd.Series([1, 2, 4, 8]))
    assert effect["effect"] == pytest.approx(2)
    assert effect["ci_low"] < 2 < effect["ci_high"]
