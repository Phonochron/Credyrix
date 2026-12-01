"""Execute public-profile notebooks from fresh kernels."""

import nbformat
from nbclient import NotebookClient

from credyrix.config import PROJECT_ROOT
from credyrix.ingestion.profiles import select_profile


def execute():
    select_profile("uci_public_demo")
    for path in sorted((PROJECT_ROOT / "notebooks/uci_public_demo").glob("*.ipynb")):
        notebook = nbformat.read(path, as_version=4)
        NotebookClient(
            notebook,
            kernel_name="credyrix",
            timeout=120,
            resources={"metadata": {"path": str(PROJECT_ROOT)}},
        ).execute()
        nbformat.write(notebook, path)
        print(f"Executed {path.name}", flush=True)


if __name__ == "__main__":
    execute()
