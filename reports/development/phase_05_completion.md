# Phase 5 completion

**Status: PASS for the public dashboard at v0.6.0.**
The isolated branch `dev/phase-05-dashboard` is based on Phase 4 commit
`4e510d3`. The baseline uv lock and sync, Ruff lint and format, and all
26 prior tests passed on the local PostgreSQL 17.4 environment. Phase 4
model files and the research workspace were preserved.

## Architecture and pages

Streamlit 1.67.0 and Plotly 6.9.0 power a native eight-page application.
The [dashboard guide](../../docs/DASHBOARD_GUIDE.md) maps the executive
overview, UCI portfolio, payment intelligence, independent synthetic
lending, credit risk demo, model performance, data governance and business
insights. Sidebar controls name the data provider. Page-level filters
state which population they change. Historical monthly rows are read for cold
database aggregations, while Streamlit caches only aggregate responses.

The explicit snapshot mode renders pinned version `phase05-public-1`
captured on 2026-12-02 Asia/Jakarta. PostgreSQL queries run in a
read-only repeatable-read transaction. Unavailable data show an error
instead of replacing the requested mode. Client-level credit/behavior and
synthetic loan status filters require PostgreSQL. Date ranges and segment
dimension controls also work from snapshot aggregates.

## Reconciliation and model evidence

Seven like-for-like groups matched between modes: portfolio KPIs, segments,
monthly outputs, status counts, transitions, synthetic metrics and approved
insights. The source manifest is `26555f7d9836b04e4d413c5805ae03d39f2f7e9b17c3aed767b71f9138925654`.
Both providers showed 30,000 labeled clients, 6,636 observed positive
outcomes (22.12%) and 180,000 monthly rows. The separate simulation shows
120 loans, 414 payments recorded through the 2024-09-30 cutoff and 75.85%
collection. Selecting May-June retained 60,000 rows and 30,000 matching
transition pairs. The PostgreSQL browser test selected the repeated
positive-status cohort and showed 5,643 clients before reset.

The E05 XGBoost artifact was checked against the independently pinned
Phase 4 hash and feature and preprocessing metadata before deserialization.
Notebook 13 cleared the resource cache and loaded a second model instance.
The same invented scenario returned 4.085% (rounded), with agreement within
1e-10 and six signed TreeSHAP contributions. The frozen threshold remains
0.23. The model was not refitted or tuned. The performance page reads only
approved frozen aggregate results: internal AP 0.5599 versus Dummy 0.2211,
ROC-AUC 0.7769, reliability, error counts, and subgroup evidence. Missing
inference artifacts disable scoring without blocking aggregate evaluation.

## Browser evidence and performance

Chrome headless rendered all eight pages at 1440x1000 and 390x844. Visual
review checked both viewports, light and dark appearance, titles, visible
charts and data labels, sidebar navigation, and absence of application
errors or page-level horizontal overflow. Browser interactions covered
PostgreSQL selection, portfolio filter/reset, invented UCI-format scenario inference,
model tabs, payment tabs and narrow sidebar navigation. Payment status
colors are grouped and exact recorded codes and transitions remain
available in tables. Narrow layouts stack KPI cards and require vertical
scrolling. The screenshots contain approved aggregate data and invented
scenario inputs only.

- [Desktop overview](assets/phase_05/desktop_overview.png)
- [Narrow portfolio](assets/phase_05/narrow_portfolio.png)
- [Dark overview](assets/phase_05/dark_overview.png)
- [Invented risk scenario result](assets/phase_05/desktop_risk_result.png)

The HTTP health endpoint was ready after 2.56 seconds. One browser run
measured desktop navigation at 2.14-7.19 seconds and narrow navigation
at 0.36-4.92 seconds including frontend and Plotly work. Switching to
cold PostgreSQL on portfolio took 5.10 seconds; applying the live
behavior filter took 2.64 seconds. Notebook provider timings were
2.5 ms snapshot, 2,719.1 ms cold database and 42.1 ms warm database.
These are local Windows observations, not latency guarantees.

## Final gates

- `uv lock --check`, locked sync, Ruff lint and Ruff format passed.
- 23 unit, 5 actual PostgreSQL integration and 14 dashboard tests passed.
  Integration checked read-only enforcement, consistency, filtered
  denominators, zero-size scope and synthetic isolation.
- Notebook 13 ran in a clean kernel and reconciled the providers, filters,
  charts and model reload. Windows Jupyter emitted its local event-loop
  and TCP warnings.
- The public tree was audited against its exact allowlist. Previous
  public input and model-reference bytes are unchanged, new evidence
  and screenshots are pinned, and the tree contains no model binaries,
  raw research material or database credentials. UCI attribution remains
  in the dashboard and release documentation.

Ready for Phase 6 review under separate authorization. Results are historical
and educational, the simulation is independent, and the model lacks
external validation. The dashboard was verified locally in Chrome.
Cloud and cross-browser performance were outside this phase.

## Dashboard usability update

The dashboard now uses warm colors in light and dark themes, a textured
background, and direct links from Overview to the portfolio, payment trends,
and credit risk demo. Charts have clearer styling and can be exported as
PNG. Page and chart entrances take about 300 ms, and interactive controls
use 180 ms transitions. Both respect the browser's reduced-motion setting.

Payments and Model Performance use Plotly's built-in orange heatmap scale.
The sidebar offers PostgreSQL only when its connection URL is configured
and valid. Verified snapshot remains the default. The development database
was checked through the dashboard provider and the Streamlit Overview page.
The portfolio summary matched the snapshot: 30,000 clients, 6,636 observed
defaults, and 180,000 monthly records. The local model passed its checksum
check and returned a 4.085% estimate for the invented test scenario.

Ruff and 14 dashboard tests passed. Browser visual review and cloud deployment
were outside the verification scope of this update.
