"""Generate an aggregate report and manifest in a new run directory."""

import argparse

from credyrix.config import PROJECT_ROOT
from credyrix.reporting.manifest import save_run
from credyrix.reporting.templates import REPORTS
from dashboard.components.filters import SYNTHETIC_SCOPES
from dashboard.services.data_provider import MODES, DataUnavailable
from dashboard.services.reporting_service import report_data, report_files


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", choices=MODES, default="snapshot")
    parser.add_argument("--report", choices=REPORTS, default="executive")
    parser.add_argument("--format", choices=("xlsx", "csv", "json"), default="xlsx")
    parser.add_argument("--output-dir", default=PROJECT_ROOT / "reports/generated")
    parser.add_argument("--months", nargs=2, metavar=("START", "END"))
    parser.add_argument("--credit-limit", nargs=2, type=int, metavar=("MIN", "MAX"))
    parser.add_argument("--loan-scope", choices=SYNTHETIC_SCOPES)
    args = parser.parse_args()
    try:
        tables, metadata = report_data(
            args.source,
            args.report,
            months=args.months,
            limits=args.credit_limit,
            loan_scope=args.loan_scope,
        )
        print(save_run(report_files(tables, metadata, args.format), args.output_dir))
    except (DataUnavailable, ValueError, OSError) as error:
        parser.exit(1, f"Report generation failed: {error}\n")


if __name__ == "__main__":
    main()
