"""Validate explicitly selected paths for a public release candidate."""

import json
from pathlib import PurePosixPath

from credyrix.config import PROJECT_ROOT
from credyrix.ingestion.source import inventory


def check_publication(paths, root=PROJECT_ROOT):
    policy = json.loads((root / "configs/publication_allowlist.json").read_text())
    selected = set(paths)
    denied = sorted(selected - set(policy["paths"]))
    if denied:
        raise ValueError(f"Publication paths are not allowed: {', '.join(denied)}")
    if any(
        PurePosixPath(path).is_absolute()
        or ".." in PurePosixPath(path).parts
        or (root / path).resolve() != root.resolve() / path
        or not (root / path).is_file()
        for path in selected
    ):
        raise ValueError("Publication inputs must be regular files in the release tree")
    pinned_paths = selected & policy["artifact_sha256"].keys()
    if (
        pinned_paths
        or any(path.startswith("notebooks/uci_public_demo/") for path in selected)
    ) and "docs/DATA_LICENSES.md" not in selected:
        raise ValueError("UCI publication requires attribution and change notices")
    for path in pinned_paths:
        if inventory(root / path)["sha256"] != policy["artifact_sha256"][path]:
            raise ValueError(f"Publication checksum mismatch: {path}")
    return sorted(selected)
