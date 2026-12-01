from credyrix import __version__
from credyrix.config import DATA_DIR, PROJECT_ROOT


def test_package_and_config():
    assert __version__
    assert (PROJECT_ROOT / "pyproject.toml").is_file()
    assert DATA_DIR == PROJECT_ROOT / "data"


def test_foundation_directories():
    for name in (
        "configs",
        "data",
        "notebooks",
        "src/credyrix",
        "sql",
        "dashboard",
        "bi",
        "artifacts",
        "reports",
        "docs",
        "scripts",
        "tests",
    ):
        assert (PROJECT_ROOT / name).is_dir(), name
