"""Execute four Phase 3 notebooks in fresh Credyrix kernels."""

import nbformat
from nbclient import NotebookClient

from credyrix.config import PROJECT_ROOT

FILES = (
    "06_business_analytics",
    "06a_payment_behavior_analysis",
    "06b_synthetic_lending_analytics",
    "07_statistical_analysis",
)


if __name__ == "__main__":
    for name in FILES:
        path = PROJECT_ROOT / "notebooks" / f"{name}.ipynb"
        notebook = nbformat.read(path, as_version=4)
        NotebookClient(
            notebook,
            kernel_name="credyrix",
            timeout=180,
            resources={"metadata": {"path": str(PROJECT_ROOT)}},
        ).execute()
        nbformat.write(notebook, path)
        print(f"{name}: passed", flush=True)
