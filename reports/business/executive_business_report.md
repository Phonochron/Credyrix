# Credyrix | Phase 3 executive business report

UCI source: I-Cheng Yeh, Default of Credit Card Clients (2009), [DOI 10.24432/C55S3H](https://doi.org/10.24432/C55S3H), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Credyrix aggregated and analyzed the source.

All findings are exploratory. UCI and the synthetic example are separate populations.

## I01 - What is the observed outcome baseline?

**uci_public_demo** | All labeled clients | Binary outcomes at client grain

6,636/30,000 (22.12%). (U01/U02) The denominator is complete for this snapshot.

Show labeled coverage alongside any comparison. Historical Taiwan sample; descriptive, unadjusted and not causal.

## I02 - How wide are typical observed limits?

**uci_public_demo** | All clients | Interquartile range

Median 140,000 NTD; middle half 50,000-240,000 NTD. (U03) The middle half spans several limit bands.

Report quartiles alongside the mean. Historical Taiwan sample; descriptive, unadjusted and not causal.

## I03 - How does positive-status frequency vary across observed months?

**uci_public_demo** | April and September monthly rows | Positive codes over all recorded codes

10.26% in 2005-04; 22.73% in 2005-09. (U07) Endpoint frequencies differ within the six recorded months.

Inspect transitions before interpreting endpoint changes. Historical Taiwan sample; descriptive, unadjusted and not causal.

## I04 - How large is the repeated-positive segment?

**uci_public_demo** | Clients with complete status history | Fixed two-or-more-month threshold and Wilson interval

5,643 clients; observed outcome share 52.84% (95% CI 51.54%-54.14%). (U08/U09) Repeated positive status identifies an observed behavioral group.

Monitor group counts with uncertainty before comparing outcomes. Historical Taiwan sample; descriptive, unadjusted and not causal.

## I05 - How much payment proxy data is usable?

**uci_public_demo** | All client-month rows | Only contiguous prior positive bills qualify

130,561/180,000 rows eligible; first month has zero. (U06/U10) The proxy omits rows by design, so eligible clients differ in coverage.

Report coverage separately and avoid imputing first-month ratios. Historical Taiwan sample; descriptive, unadjusted and not causal.

## I06 - Does the lagged-payment contrast warrant follow-up?

**uci_public_demo** | Labeled clients with at least three eligible months | Client-level rate difference with Holm adjustment

Difference 11.61 pp (95% CI 10.64 to 12.57); adjusted p=5.42e-109. (H4) The effect describes this proxy-defined comparison without adjustment for other factors.

Check robustness to the proxy rule before operational use. Historical Taiwan sample; descriptive, unadjusted and not causal.

## I07 - How much of scheduled cash was collected?

**original_synthetic** | Synthetic schedules due through 2024-09-30 | Allocate by schedule and cap credit at amount due

8,468,838/11,164,623 demo cents (75.85%). (S02) Gross cash can differ from credited cash because of future-due allocations or excess.

Display credited and gross cash separately. Independent synthetic schedules in demo cents; no real portfolio inference.

## I08 - What remains overdue in the synthetic snapshot?

**original_synthetic** | Past-due synthetic schedules at 2024-09-30 | Remaining due after cutoff-filtered payments

121 obligations remain overdue; maximum DPD 234 days. (S04) The view describes open scheduled obligations only.

Prioritize aged obligations in a demonstration workflow. Independent synthetic schedules in demo cents; no real portfolio inference.
