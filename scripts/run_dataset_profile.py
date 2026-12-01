"""Materialize the licensed public profile and separate synthetic tables."""

import argparse
import json

from credyrix.config import PROJECT_ROOT
from credyrix.ingestion.profiles import select_profile
from credyrix.ingestion.source import inventory
from credyrix.ingestion.uci import load, monthly_history
from credyrix.transformation.synthetic import generate


def run(name, root=PROJECT_ROOT):
    profile = select_profile(name, root)
    clients = load(root, profile)
    monthly = monthly_history(clients)
    loans, schedules, payments = generate(profile["synthetic_seed"])
    output = root / profile["output"]
    output.mkdir(parents=True, exist_ok=True)
    tables = {
        "uci_clients": clients,
        "uci_monthly_history": monthly,
        "synthetic_loans": loans,
        "synthetic_schedules": schedules,
        "synthetic_payments": payments,
    }
    manifest = {}
    for table, frame in tables.items():
        path = output / f"{table}.csv"
        frame.to_csv(path, index=False, lineterminator="\n")
        manifest[table] = {
            **inventory(path),
            "rows": len(frame),
            "origin": "uci_public_demo"
            if table.startswith("uci_")
            else "original_synthetic",
        }
    summary = {
        "profile": name,
        "source": inventory(root / profile["input"]),
        "tables": manifest,
    }
    (output / "manifest.json").write_text(
        json.dumps(summary, indent=2) + "\n", encoding="utf-8"
    )
    return summary


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--profile", required=True)
    print(json.dumps(run(parser.parse_args().profile), indent=2))
