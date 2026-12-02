"""Exercise the Reporting Center's generation and download controls."""

from streamlit.testing.v1 import AppTest

from credyrix.config import PROJECT_ROOT


def test_reporting_center_download():
    page = AppTest.from_file(
        PROJECT_ROOT / "dashboard/pages/reporting_center.py", default_timeout=45
    ).run()
    assert not page.exception
    assert not page.error
    page.button[0].click().run()
    assert not page.exception
    assert not page.error
    assert len(page.get("download_button")) == 2
    request, files = page.session_state["report_download"]
    assert request[:3] == ("snapshot", "executive", "xlsx")
    assert files["credyrix-executive.xlsx"].startswith(b"PK")
