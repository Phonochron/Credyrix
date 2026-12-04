"""Run system integration validation from the repository in a fresh kernel."""

import nbformat
from nbclient import NotebookClient

from credyrix.config import PROJECT_ROOT


def main():
    path = PROJECT_ROOT / "notebooks/16_system_integration_validation.ipynb"
    notebook = nbformat.read(path, as_version=4)
    NotebookClient(
        notebook,
        kernel_name="credyrix",
        timeout=180,
        resources={"metadata": {"path": str(PROJECT_ROOT)}},
    ).execute()
    for cell in notebook.cells:
        for output in cell.get("outputs", []):
            if output.output_type == "stream":
                output.text = output.text.replace(str(PROJECT_ROOT), "<repository>")
    nbformat.write(notebook, path)
    print("16_system_integration_validation: passed")


if __name__ == "__main__":
    main()
