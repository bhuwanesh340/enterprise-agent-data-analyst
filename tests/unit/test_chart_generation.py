from __future__ import annotations

from pathlib import Path

import pandas as pd

from app.tools.chart_tool import ChartTool


def test_chart_tool_renders_image_file(tmp_path):
    frame = pd.DataFrame({"month": ["2026-01", "2026-02"], "revenue": [100, 150]})
    destination = tmp_path / "charts" / "revenue.png"

    chart_type = ChartTool().render_chart(frame, destination, title="Revenue")

    assert chart_type in {"bar", "line", "table"}
    assert Path(destination).is_file()
    assert destination.stat().st_size > 0
