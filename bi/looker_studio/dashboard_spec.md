# Looker Studio pages

| Page | Visuals and controls | Scope |
| --- | --- | --- |
| Executive Summary | Client, labeled population, default count and default rate scorecards. Show the portfolio credit-limit quartiles. | Historical UCI cohort. |
| Customer Portfolio | Segment population bars, median credit-limit bars and default rate. Default to one segment dimension and filter within it. | Segment rows are mutually exclusive within one dimension only. |
| Payment Performance | Month trends for record counts and status rates, median bill and payment amounts, stacked counts by status code. Date range from April to September 2005. | Client-month observations. Keep status distribution charts on their separate source. |
| Synthetic Operations | Loan count and collection scorecards, overdue schedules and remaining due bars. Show cutoff and clearly label synthetic currency. | Independent simulation as of 2024-09-30. |

Add UCI source attribution and historical limitations to the three UCI pages.
Show the synthetic label and independent population on the fourth. Do not
average source ratios or join across the two profiles.

For each calculated rate, create a chart field that divides the summed
numerator by the summed denominator. Use the mappings in
[`metric_mapping.csv`](metric_mapping.csv). A zero denominator should display
as unavailable. For the Customer Portfolio page, keep exactly one
`dimension` selected before totaling across segments. For Payment Performance,
use `month` as the date range dimension for both payment sources, restricted
to April through September 2005. Display NTD for bill, payment, and
credit-limit measures and synthetic cents for outstanding balances.

Label all four pages as educational. On UCI pages, show the historical
population and credit I-Cheng Yeh and the UCI Default of Credit Card Clients
dataset under CC BY 4.0. On Synthetic Operations, display the independent
simulation population and cutoff date.
