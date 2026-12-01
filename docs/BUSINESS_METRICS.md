# Phase 3 business metrics

UCI metrics describe the April-September 2005 Taiwan sample and an observed
next-month label. Synthetic metrics use original synthetic loans, demo cents,
and the fixed inclusive cutoff **2024-09-30**. There are no cross-profile joins.

| ID and objective | Grain, source and scope | Calculation and denominator | Validation |
|---|---|---|---|
| U01 Client and label coverage | Client. uci_clients and uci_outcomes, all clients | Counts of distinct core client keys and matching non-null labels. Coverage divides labeled by total clients. | Core client and outcome counts, left join does not expand rows. |
| U02 Observed default share | Client. uci_outcomes, labeled clients | Sum of binary next-month outcomes / labeled count. Percent equivalent of a proportion. | Count both label values and reconcile total. |
| U03 Credit limit distribution | Client. uci_clients, observed limits | Mean, median, P25 and P75 of credit limits, NTD. Mean divides sum by valid clients. | Recalculate quantiles in NumPy/pandas. |
| U04 Statement and paid amounts | Client-month. uci_monthly_history, reported months | Count, median, P25 and P75 of monthly bill and paid amounts, NTD. Keep signed bills. | Match monthly counts and compare quantiles. |
| U05 Utilization proxy | Client-month then client. Monthly bill and client credit limit | Signed bill / positive limit, average available ratios per client. Values can be negative or exceed one. | Check denominator and reconcile six observations per complete client. |
| U06 Lagged paid-to-bill proxy | Client-month then client. Monthly history | Paid amount in month t / strictly positive bill in the preceding observed calendar month. The April row and missing/gapped/nonpositive prior bills are ineligible. Average eligible ratios per client for inference. | Fixture tests include zero, gaps and first month. |
| U07 Positive repayment status | Client-month. UCI monthly history | Rows with code > 0 divided by rows with a recorded code. Reserved/underspecified -2 and 0 are counted separately. | Compare code counts with monthly row counts. |
| U08 Transitions and repeated positive statuses | Client and client-month. Monthly history | Count contiguous month pairs by previous/current raw code. Repeated means at least two positive-code months per client. | Confirm at most five transitions per full-history client and reconcile eligible pairs. |
| U09 Segments | Client. Limit and history joined to outcomes after segmentation | Credit limit bands below 100k, 100k to below 250k, and at least 250k NTD. Behavior bands zero, one, or two or more positive months in complete histories. Segment share is segment clients / all clients. Within-segment outcome rate uses labeled clients. Wilson 95% intervals. | Check thresholds and total clients per independent dimension. |
| U10 Completeness | Client/client-month. UCI outcome and monthly sources | Count missing bills, payments and statuses, missing labels, complete client histories and eligible proxy ratios. | Reconcile covered plus missing rows to source counts. |
| S01 Loan and schedule exposure | Synthetic. Loans originated through cutoff and their schedules | Count loans and due/future schedules. Sum due cents for schedules due by cutoff. | Reconcile all schedules by loan and maturity bucket. |
| S02 Collected amount and collection rate | Synthetic. Schedule and allocated payments | Gross cash through cutoff. For due schedules, credit payments against their own key, capped at due cents. Collection rate = credited cents / total due cents. Report early cash for future schedules and overpayment separately. | Independently reconcile cash, matured amounts, future allocation and excess. |
| S03 On-time fulfillment | Synthetic matured schedules | Count schedules paid in full by due date / schedules due through cutoff. Early payments qualify. | Partial-payment fixture and unpaid schedules remain in denominator. |
| S04 Overdue and DPD | Synthetic, due strictly before cutoff and not fully funded | Count affected obligations and sum their remaining scheduled cents. DPD is cutoff minus due date in days, with median and max over overdue obligations. | Fixtures distinguish due today, past due, future due and post-cutoff payments. |

Nonapplicable ratios are null when denominators are zero. Summaries exclude missing
observations from their eligible denominator and publish coverage counts. A complete
history requires all six statuses. A nonpositive bill is never a U06 denominator.
Neither U05 nor U06 is a ledger or allocation metric. UCI describes recorded
monthly payments and statements but does not identify which statement a payment
settled. Segment cutoffs are exploratory display rules, with no outcome-guided
threshold search or demographic eligibility criteria. Snapshot results are not a
live risk forecast. Synthetic remaining scheduled cents are obligation amounts,
not an outstanding loan balance, realized loss or PAR30.
