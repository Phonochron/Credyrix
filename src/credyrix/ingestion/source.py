"""Read local source metadata without modifying the source."""

from hashlib import file_digest


def inventory(path):
    with path.open("rb") as stream:
        checksum = file_digest(stream, "sha256").hexdigest()
    return {"file": path.name, "bytes": path.stat().st_size, "sha256": checksum}
