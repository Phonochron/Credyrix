"""Execute both Phase 6 notebooks in separate clean local kernels."""

import nbformat
from nbclient import NotebookClient

from credyrix.config import PROJECT_ROOT

NOTEBOOKS = ("14_reporting_automation", "15_business_intelligence_export")


def main():
    for name in NOTEBOOKS:
        path = PROJECT_ROOT / f"notebooks/{name}.ipynb"
        notebook = nbformat.read(path, as_version=4)
        NotebookClient(
            notebook,
            kernel_name="credyrix",
            timeout=180,
            resources={"metadata": {"path": str(PROJECT_ROOT)}},
        ).execute()
        nbformat.write(notebook, path)
        print(f"{name}: passed")


if __name__ == "__main__":
    main()
