import pandas as pd
import pytest

from attrition_analysis import config, report


@pytest.mark.parametrize("value,text", [(13614492, "13.61M"), (6502.93, "6.5K"), (850, "850"), (-2500, "-2.5K")])
def test_money(value, text):
    assert report.money(value) == text


def test_render_from_committed_tables_is_stable():
    """Rendering FINDINGS.md from the saved tables gives exactly the committed file."""
    results = {p.stem: pd.read_csv(p) for p in sorted(config.TABLES_DIR.glob("*.csv"))}
    expected = (config.REPORTS_DIR / "FINDINGS.md").read_text(encoding="utf-8")
    assert report.render(results) == expected
