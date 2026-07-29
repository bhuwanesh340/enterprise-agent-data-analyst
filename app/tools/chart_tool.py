"""Chart generation helper built on matplotlib."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import matplotlib
import matplotlib.pyplot as plt
import pandas as pd

matplotlib.use("Agg")


@dataclass(slots=True)
class ChartTool:
    """Generate chart images from pandas DataFrames."""

    def render_chart(self, frame: pd.DataFrame, destination: Path, title: str) -> str:
        destination.parent.mkdir(parents=True, exist_ok=True)

        if frame.empty:
            fig, axis = plt.subplots(figsize=(8, 4))
            axis.text(0.5, 0.5, "No data available", ha="center", va="center")
            axis.set_axis_off()
            chart_type = "table"
        else:
            fig, axis = plt.subplots(figsize=(10, 5))
            numeric_columns = [column for column in frame.columns if pd.api.types.is_numeric_dtype(frame[column])]
            category_columns = [column for column in frame.columns if column not in numeric_columns]

            if numeric_columns and category_columns:
                x_col = category_columns[0]
                y_col = numeric_columns[0]
                frame.plot(kind="bar", x=x_col, y=y_col, ax=axis, legend=False)
                axis.set_ylabel(y_col)
                chart_type = "bar"
            elif numeric_columns:
                y_col = numeric_columns[0]
                frame[y_col].plot(kind="line", marker="o", ax=axis)
                axis.set_ylabel(y_col)
                chart_type = "line"
            else:
                axis.axis("off")
                axis.table(cellText=frame.values, colLabels=frame.columns, loc="center")
                chart_type = "table"

            axis.set_title(title)

        fig.tight_layout()
        fig.savefig(destination, dpi=150)
        plt.close(fig)
        return chart_type
