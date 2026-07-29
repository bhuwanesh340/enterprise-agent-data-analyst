"""DuckDB helpers for local CSV, Parquet, and SQL execution."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

import pandas as pd

from app.config import Settings, get_settings


def _safe_identifier(value: str) -> str:
    import re

    identifier = re.sub(r"\W+", "_", value).strip("_").lower()
    return identifier or "dataset"


@dataclass(slots=True)
class DuckDBTool:
    """A thin wrapper over a local DuckDB database."""

    database_path: Path

    @classmethod
    def from_settings(cls, settings: Settings | None = None) -> "DuckDBTool":
        active_settings = settings or get_settings()
        active_settings.duckdb_path.parent.mkdir(parents=True, exist_ok=True)
        return cls(database_path=active_settings.duckdb_path)

    def _connect(self):
        import duckdb

        self.database_path.parent.mkdir(parents=True, exist_ok=True)
        return duckdb.connect(str(self.database_path))

    def register_csv(self, table_name: str, csv_path: Path) -> str:
        """Register a CSV file as a view in DuckDB."""

        view_name = _safe_identifier(table_name)
        with self._connect() as connection:
            frame = pd.read_csv(csv_path)
            temp_name = f"_{view_name}_source"
            connection.register(temp_name, frame)
            connection.execute(
                f'CREATE OR REPLACE TABLE "{view_name}" AS SELECT * FROM "{temp_name}"'  # nosec B608
            )
        return view_name

    def register_parquet(self, table_name: str, parquet_path: Path) -> str:
        """Register a Parquet file as a view in DuckDB."""

        view_name = _safe_identifier(table_name)
        with self._connect() as connection:
            frame = pd.read_parquet(parquet_path)
            temp_name = f"_{view_name}_source"
            connection.register(temp_name, frame)
            connection.execute(
                f'CREATE OR REPLACE TABLE "{view_name}" AS SELECT * FROM "{temp_name}"'  # nosec B608
            )
        return view_name

    def list_tables(self) -> list[str]:
        """Return all tables and views in the local DuckDB database."""

        with self._connect() as connection:
            rows = connection.execute("SHOW TABLES").fetchall()
        return [str(row[0]) for row in rows]

    def describe_schema(self, table_name: str) -> list[dict[str, Any]]:
        """Return column metadata for a registered table or view."""

        with self._connect() as connection:
            rows = connection.execute(
                f'DESCRIBE SELECT * FROM "{_safe_identifier(table_name)}"'  # nosec B608
            ).fetchall()
        return [
            {
                "column_name": str(row[0]),
                "data_type": str(row[1]),
                "nullable": str(row[2]).upper() == "YES",
            }
            for row in rows
        ]

    def execute_query(self, sql_text: str) -> pd.DataFrame:
        """Execute a validated SQL query and return a pandas DataFrame."""

        with self._connect() as connection:
            return connection.execute(sql_text).fetchdf()
