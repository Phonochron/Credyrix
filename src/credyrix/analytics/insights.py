"""Turn reconciled aggregates into scoped, reproducible findings."""

UCI_LIMIT = "Historical Taiwan sample; descriptive, unadjusted and not causal."
SYNTHETIC_LIMIT = (
    "Independent synthetic schedules in demo cents; no real portfolio inference."
)


def build(portfolio, segments, monthly, lending, tests):
    first, last = monthly.iloc[0], monthly.iloc[-1]
    limits = portfolio["credit_limit_ntd"]
    repeated = segments.loc[
        segments.dimension.eq("positive_months") & segments.segment.eq("two_or_more")
    ].iloc[0]
    h4 = tests.set_index("hypothesis").loc["H4"]
    cutoff = lending["as_of"]

    def insight(
        id_,
        question,
        population,
        method,
        finding,
        evidence,
        interpretation,
        recommendation,
        synthetic=False,
    ):
        return {
            "id": id_,
            "question": question,
            "profile": "original_synthetic" if synthetic else "uci_public_demo",
            "population": population,
            "method": method,
            "finding": finding,
            "evidence": evidence,
            "interpretation": interpretation,
            "recommendation": recommendation,
            "limitations": SYNTHETIC_LIMIT if synthetic else UCI_LIMIT,
        }

    return [
        insight(
            "I01",
            "What is the observed outcome baseline?",
            "All labeled clients",
            "Binary outcomes at client grain",
            f"{portfolio['observed_defaults']:,}/{portfolio['labeled_clients']:,} ({portfolio['observed_default_share']:.2%}).",
            "U01/U02",
            "The denominator is complete for this snapshot.",
            "Show labeled coverage alongside any comparison.",
        ),
        insight(
            "I02",
            "How wide are typical observed limits?",
            "All clients",
            "Interquartile range",
            f"Median {limits['median']:,.0f} NTD; middle half {limits['p25']:,.0f}-{limits['p75']:,.0f} NTD.",
            "U03",
            "The middle half spans several limit bands.",
            "Report quartiles alongside the mean.",
        ),
        insight(
            "I03",
            "How does positive-status frequency vary across observed months?",
            "April and September monthly rows",
            "Positive codes over all recorded codes",
            f"{first.positive_status_share:.2%} in {first.month:%Y-%m}; {last.positive_status_share:.2%} in {last.month:%Y-%m}.",
            "U07",
            "Endpoint frequencies differ within the six recorded months.",
            "Inspect transitions before interpreting endpoint changes.",
        ),
        insight(
            "I04",
            "How large is the repeated-positive segment?",
            "Clients with complete status history",
            "Fixed two-or-more-month threshold and Wilson interval",
            f"{repeated.clients:,} clients; observed outcome share {repeated.observed_default_share:.2%} "
            f"(95% CI {repeated.ci_low:.2%}-{repeated.ci_high:.2%}).",
            "U08/U09",
            "Repeated positive status identifies an observed behavioral group.",
            "Monitor group counts with uncertainty before comparing outcomes.",
        ),
        insight(
            "I05",
            "How much payment proxy data is usable?",
            "All client-month rows",
            "Only contiguous prior positive bills qualify",
            f"{portfolio['eligible_paid_bill_rows']:,}/{portfolio['monthly_rows']:,} rows eligible; first month has zero.",
            "U06/U10",
            "The proxy omits rows by design, so eligible clients differ in coverage.",
            "Report coverage separately and avoid imputing first-month ratios.",
        ),
        insight(
            "I06",
            "Does the lagged-payment contrast warrant follow-up?",
            "Labeled clients with at least three eligible months",
            "Client-level rate difference with Holm adjustment",
            f"Difference {h4.effect:.2f} pp (95% CI {h4.ci_low:.2f} to {h4.ci_high:.2f}); adjusted p={h4.p_holm_display}.",
            "H4",
            "The effect describes this proxy-defined comparison without adjustment for other factors.",
            "Check robustness to the proxy rule before operational use.",
        ),
        insight(
            "I07",
            "How much of scheduled cash was collected?",
            f"Synthetic schedules due through {cutoff}",
            "Allocate by schedule and cap credit at amount due",
            f"{lending['credited_due_cents']:,}/{lending['due_cents']:,} demo cents ({lending['collection_rate']:.2%}).",
            "S02",
            "Gross cash can differ from credited cash because of future-due allocations or excess.",
            "Display credited and gross cash separately.",
            True,
        ),
        insight(
            "I08",
            "What remains overdue in the synthetic snapshot?",
            f"Past-due synthetic schedules at {cutoff}",
            "Remaining due after cutoff-filtered payments",
            f"{lending['overdue_schedules']} obligations remain overdue; maximum DPD {lending['max_days_past_due']} days.",
            "S04",
            "The view describes open scheduled obligations only.",
            "Prioritize aged obligations in a demonstration workflow.",
            True,
        ),
    ]


def executive_report(insights):
    lines = [
        "# Credyrix | Phase 3 executive business report",
        "",
        (
            "UCI source: I-Cheng Yeh, Default of Credit Card Clients (2009), "
            "[DOI 10.24432/C55S3H](https://doi.org/10.24432/C55S3H), "
            "[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Credyrix aggregated and analyzed the source."
        ),
        "",
        "All findings are exploratory. UCI and the synthetic example are separate populations.",
        "",
    ]
    for item in insights:
        lines.extend(
            [
                f"## {item['id']} - {item['question']}",
                "",
                f"**{item['profile']}** | {item['population']} | {item['method']}",
                "",
                f"{item['finding']} ({item['evidence']}) {item['interpretation']}",
                "",
                f"{item['recommendation']} {item['limitations']}",
                "",
            ]
        )
    return "\n".join(lines)
