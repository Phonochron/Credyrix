"""Execute the dashboard validation notebook in a fresh Credyrix kernel."""

import nbformat
from nbclient import NotebookClient

from credyrix.config import PROJECT_ROOT

if __name__ == "__main__":
    path = PROJECT_ROOT / "notebooks/13_dashboard_data_validation.ipynb"
    notebook = nbformat.read(path, as_version=4)
    NotebookClient(
        notebook,
        kernel_name="credyrix",
        timeout=180,
        resources={"metadata": {"path": str(PROJECT_ROOT)}},
    ).execute()
    nbformat.write(notebook, path)
    print("13_dashboard_data_validation: passed")
