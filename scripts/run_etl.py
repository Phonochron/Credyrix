"""Load the verified public snapshot into PostgreSQL."""

import argparse
import json

from credyrix.database.connection import database
from credyrix.database.etl import require_public_profile, run

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--profile", default="uci_public_demo")
    options = parser.parse_args()
    try:
        require_public_profile(options.profile)
        with database() as engine:
            print(json.dumps(run(engine, options.profile), default=str))
    except (ValueError, RuntimeError) as error:
        parser.exit(
            status=1,
            message=json.dumps({"status": "failed", "error": str(error)}) + "\n",
        )
