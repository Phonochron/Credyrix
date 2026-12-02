"""Generate the versioned BI aggregate CSV files and a checksum manifest."""

import argparse

from credyrix.config import PROJECT_ROOT
from credyrix.reporting.manifest import save_run
from dashboard.services.data_provider import MODES, DataUnavailable
from dashboard.services.reporting_service import bi_files


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", choices=MODES, default="snapshot")
    parser.add_argument("--format", choices=("csv", "json"), default="csv")
    parser.add_argument("--output-dir", default=PROJECT_ROOT / "reports/generated")
    args = parser.parse_args()
    try:
        print(save_run(bi_files(args.source, args.format), args.output_dir))
    except (DataUnavailable, ValueError, OSError) as error:
        parser.exit(1, f"BI export failed: {error}\n")


if __name__ == "__main__":
    main()
