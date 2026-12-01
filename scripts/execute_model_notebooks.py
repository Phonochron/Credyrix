"""Execute the five Phase 4 notebooks without training or reselection."""

import nbformat
from nbclient import NotebookClient

from credyrix.config import PROJECT_ROOT

FILES = (
    "08_feature_engineering",
    "09_baseline_models",
    "10_model_comparison",
    "11_model_evaluation",
    "12_model_explainability",
)


if __name__ == "__main__":
    for name in FILES:
        path = PROJECT_ROOT / "notebooks" / f"{name}.ipynb"
        nb = nbformat.read(path, as_version=4)
        NotebookClient(
            nb,
            kernel_name="credyrix",
            timeout=180,
            resources={"metadata": {"path": str(PROJECT_ROOT)}},
        ).execute()
        nbformat.write(nb, path)
        print(f"{name}: passed", flush=True)
