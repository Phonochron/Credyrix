"""Write report checksums and reserve output folders without overwriting."""

from datetime import UTC, datetime
from hashlib import sha256
from pathlib import Path
from tempfile import mkdtemp

from credyrix.reporting.exports import json_bytes


def manifest(files, metadata, *, generated_at=None):
    return json_bytes(
        {
            "status": "validated",
            "generated_at_utc": generated_at or datetime.now(UTC).isoformat(),
            "source": metadata,
            "artifacts": {
                name: {"sha256": sha256(content).hexdigest(), "bytes": len(content)}
                for name, content in files.items()
            },
        }
    )


def save_run(files, directory):
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)
    output = Path(mkdtemp(prefix="credyrix-", dir=directory))
    for name, content in files.items():
        (output / name).write_bytes(content)
    return output
