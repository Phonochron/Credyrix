# Exploratory statistical analysis plan

Each contrast uses one observation per labeled UCI client. All tests are two-sided.
Declare four contrasts before executing the notebook. The null is equality of the
specified rate or mean, and the alternative is a difference.

1. **H1**. Observed default share among clients with at least one positive repayment
   status versus zero in a complete six-month status history.
2. **H2**. Mean log credit limit among outcome-1 versus outcome-0 clients. Use Welch's
   test, which permits unequal variances. Exponentiate the estimate and interval to
   express the geometric mean ratio. Log transform addresses right skew.
3. **H3**. Observed default share for client-average utilization proxy at least
   50% versus below 50%, using all six usable observations.
4. **H4**. Observed default share for client-average lagged payment-to-bill proxy
   below 25% versus at least 25%, requiring at least three eligible ratios.

For proportions use a pooled two-proportion z-test and Newcombe 95% intervals for
the unadjusted risk difference in percentage points. Require at least five observed
successes and failures in each group. Use Holm adjustment across all four p-values.
Intervals are marginal, not simultaneous. Report sample sizes, group estimates,
effect directions and interval limits. Check uniqueness, sample sizes, variance,
and log-distribution summaries. Independence across client IDs is assumed; sampling
representativeness and household clustering cannot be verified. Group comparisons
are unadjusted, exploratory, and neither causal nor predictive performance. Fixed
heuristic thresholds were selected for explanation only.

Extremely small p-values can underflow in the numeric columns. The companion
log10 fields preserve the raw and Holm-adjusted magnitudes. The display field
shows the log10 form when needed.
