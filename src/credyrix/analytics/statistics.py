"""Exploratory, predeclared client-level contrasts."""

import numpy as np
import pandas as pd
from scipy.stats import norm, ttest_ind
from statsmodels.stats.proportion import confint_proportions_2indep, proportions_ztest


def rate_difference(first, second):
    samples = [len(first), len(second)]
    successes = [int(first.sum()), int(second.sum())]
    if any(min(k, n - k) < 5 for k, n in zip(successes, samples, strict=True)):
        raise ValueError(
            "Rate contrast requires at least five of each outcome per group"
        )
    rates = [k / n for k, n in zip(successes, samples, strict=True)]
    low, high = confint_proportions_2indep(
        successes[0], samples[0], successes[1], samples[1], method="newcomb"
    )
    z, p = proportions_ztest(successes, samples)
    return {
        "n_a": samples[0],
        "n_b": samples[1],
        "group_a_estimate": rates[0],
        "group_b_estimate": rates[1],
        "effect": 100 * (rates[0] - rates[1]),
        "ci_low": 100 * low,
        "ci_high": 100 * high,
        "p_value": p,
        "log10_p": (np.log(2) + norm.logsf(abs(z))) / np.log(10),
        "effect_unit": "percentage_points",
        "method": "two-proportion z / Newcombe 95%",
    }


def geometric_mean_ratio(first, second):
    first, second = (np.log(group.to_numpy(dtype=float)) for group in (first, second))
    if min(len(first), len(second)) < 2 or any(
        not np.isfinite(a).all() or a.std() == 0 for a in (first, second)
    ):
        raise ValueError(
            "Welch contrast requires finite log amounts and nonzero group variance"
        )
    result = ttest_ind(first, second, equal_var=False)
    interval = result.confidence_interval()
    return {
        "n_a": len(first),
        "n_b": len(second),
        "group_a_estimate": np.exp(first.mean()),
        "group_b_estimate": np.exp(second.mean()),
        "effect": np.exp(first.mean() - second.mean()),
        "ci_low": np.exp(interval.low),
        "ci_high": np.exp(interval.high),
        "p_value": result.pvalue,
        "log10_p": np.log10(result.pvalue),
        "effect_unit": "geometric_mean_ratio",
        "method": "Welch on log NTD / 95% interval",
        "log_sd_a": first.std(ddof=1),
        "log_sd_b": second.std(ddof=1),
    }


def evaluate(clients):
    if clients.client_id.duplicated().any():
        raise ValueError("Statistical contrasts require one row per client")
    labeled = clients.dropna(subset=["outcome"])
    if not labeled.outcome.isin([0, 1]).all():
        raise ValueError("Outcome must be binary")
    history = labeled.loc[labeled.status_months.eq(6)]
    utilization = labeled.loc[labeled.utilization_months.eq(6)].dropna(
        subset=["mean_utilization_proxy"]
    )
    coverage = labeled.loc[labeled.eligible_paid_bill_months.ge(3)].dropna(
        subset=["mean_paid_to_prior_bill_proxy"]
    )

    def contrast(id_, group, mask, a, b):
        return {
            "hypothesis": id_,
            "group_a": a,
            "group_b": b,
            **rate_difference(group.loc[mask, "outcome"], group.loc[~mask, "outcome"]),
        }

    clean_limits = labeled.loc[labeled.credit_limit_ntd.gt(0)]
    results = [
        contrast(
            "H1",
            history,
            history.positive_months.gt(0),
            "any positive month",
            "zero positive months",
        ),
        {
            "hypothesis": "H2",
            "group_a": "outcome=1",
            "group_b": "outcome=0",
            **geometric_mean_ratio(
                clean_limits.loc[clean_limits.outcome.eq(1), "credit_limit_ntd"],
                clean_limits.loc[clean_limits.outcome.eq(0), "credit_limit_ntd"],
            ),
        },
        contrast(
            "H3",
            utilization,
            utilization.mean_utilization_proxy.ge(0.5),
            "proxy >=0.50",
            "proxy <0.50",
        ),
        contrast(
            "H4",
            coverage,
            coverage.mean_paid_to_prior_bill_proxy.lt(0.25),
            "proxy <0.25",
            "proxy >=0.25",
        ),
    ]
    frame = pd.DataFrame(results)
    # Apply the step-down adjustment in log space for very small probabilities.
    ranked = frame.log10_p.sort_values()
    adjusted = (ranked + np.log10(np.arange(len(frame), 0, -1))).cummax().clip(upper=0)
    frame["log10_p_holm"] = adjusted
    frame["p_holm"] = 10**frame.log10_p_holm
    frame["p_holm_display"] = [
        f"{p:.3g}" if p > 0 else f"10^({log_p:.2f})"
        for p, log_p in zip(frame.p_holm, frame.log10_p_holm, strict=True)
    ]
    return frame
