# Business analytics completion

**Status: PASS for the public profile at v0.4.0.**
Branch `dev/phase-03-business-analytics` starts at Phase 2 commit `7d88cf2`.
Its baseline passed uv lock and sync, Ruff lint and format, and all 15 tests.
The Phase 2 database was at revision `0003_public_etl`. Phase 3 uses a separate
local PostgreSQL 17.4 database on the same isolated cluster. It migrated to
`0004_business_analytics` and loaded the unchanged public manifest with zero
rejected rows. The Phase 2 branch and the research workspace were preserved.

## Portfolio and behavior

The [metric catalog](../../docs/BUSINESS_METRICS.md) defines U01-U10 and
S01-S04. The UCI population reconciled to 30,000 clients, 30,000 labels
and 180,000 historical monthly observations. The observed next-month
outcome share was **22.12%** (6,636 of 30,000). Mean and median limits were
167,484 NTD and 140,000 NTD; the middle half was 50,000-240,000 NTD.
No labels, bills, paid amounts, or statuses were missing.

| Behavioral segment | Clients | Population share | Observed outcome share | Wilson 95% interval |
|---|---:|---:|---:|---:|
| Zero positive months | 19,931 | 66.44% | 11.71% | 11.27%-12.16% |
| One positive month | 4,426 | 14.75% | 29.82% | 28.49%-31.19% |
| Two or more | 5,643 | 18.81% | 52.84% | 51.54%-54.14% |

The credit limit bands contained 11,450 below 100k NTD, 11,483 in
100k to below 250k, and 7,067 at least 250k. Their respective observed shares
were 29.80%, 19.47% and 13.98%. The runner stores Wilson intervals and
coverage for both independent segment dimensions.

The April-to-September endpoints had 10.26% and 22.73% positive recorded
status, monthly median utilization proxy of 18.52% and 31.40%, and median
bills of 17,071 and 22,381.50 NTD. The six months yielded 150,000
contiguous transitions. A positive prior bill existed for 130,561 rows,
with zero eligible rows in April. No precise payment-to-statement
allocation was inferred; -2 and 0 codes were retained separately.

## Independent synthetic lending

At 2024-09-30, 120 original synthetic loans had 535 due and 9 future
schedules. Of 11,164,623 demo cents due, 8,468,838 were credited (**75.85%**).
Gross observed cash was the same at this cutoff. There were no excess or
future credits in this snapshot. 137 of 535 schedules were funded by
their due date (**25.61%**). 121 overdue obligations had 2,695,785 remaining
scheduled demo cents and median/max DPD of 117/234 days. The multiple,
partial and early allocation rules were exercised with independent unit
fixtures. No PAR30 or loan-balance metric is claimed.

## Exploratory inference

Each contrast uses one observation per eligible labeled client. Rate
intervals are marginal Newcombe 95% intervals, with a two-proportion z-test.
The credit limit contrast uses Welch's test of log limits. Minimum outcome
counts, uniqueness and nonzero log-group variance were checked. Samples
are historical, unadjusted and may not be independently representative.

| Hypothesis | Group A / B size | Effect | 95% interval | Holm p |
|---|---:|---:|---:|---:|
| H1 Any positive vs zero positive months | 10,069 / 19,931 | +31.01 pp | +29.95 to +32.08 pp | 10^(-812.38) |
| H2 Outcome-1 vs outcome-0 geometric mean credit limit | 6,636 / 23,364 | 0.675 ratio | 0.657 to 0.693 | 1.18e-182 |
| H3 Utilization proxy at least 0.50 vs below | 11,059 / 18,941 | +10.02 pp | +9.02 to +11.03 pp | 1.59e-90 |
| H4 Lagged paid-to-bill proxy below 0.25 vs at least 0.25 | 16,467 / 10,070 | +11.61 pp | +10.64 to +12.57 pp | 5.42e-109 |

Raw p-values and group estimates are in the generated result CSV. H1
uses log space to preserve a p-value below floating-point range. Magnitudes
are descriptive comparisons, not causal effects or current risk estimates.
The [eight evidence-based insights](../business/executive_business_report.md)
connect coverage, portfolio distribution, behavior and synthetic operations
to practical questions, recommended follow-up, and their limitations.

## Verification and release

- Ten new [SQL queries](../../sql/analytics/phase_03_business.sql) cover
  population, credit limits, monthly codes, behavior segments, transitions,
  proxy eligibility, medians, synthetic maturity, on-time and overdue amounts.
  All executed and reconciled against representative Python KPIs.
  The existing 16 Phase 2 queries remain intact.
- The approved manifest SHA-256
  `26555f7d9836b04e4d413c5805ae03d39f2f7e9b17c3aed767b71f9138925654`
  and source files were verified. Repeated runs produced byte-identical
  hashes for seven aggregate data files and the executive report.
- All four Phase 3 notebooks ran from clean kernels against PostgreSQL
  and saved labeled chart outputs. The local Windows Jupyter loop/TCP
  warnings did not prevent execution. No connection credentials appear
  in the notebooks.
- Final uv lock, locked sync, Ruff lint and format, 17 unit tests and
  3 PostgreSQL integration tests passed. Real integration tests verified
  migrations, rollback, idempotency, SQL grain and lagged time alignment.
- The committed tree is checked against the publication allowlist. The
  raw UCI CSV, public manifest and five inputs are byte-identical to the
  baseline. UCI attribution is retained. No suspended research material
  was accessed or included.

Ready for Phase 4 review subject to separate authorization. The historical
UCI data do not establish applicability to current borrowers in Indonesia.
Future predictive work must protect held-out outcomes and fit preprocessing
and thresholds on training data only.
