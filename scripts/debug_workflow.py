"""
Run this script to trace every LangGraph node's input and output.

Usage:
    python scripts/debug_workflow.py           # uses Ollama if available
    python scripts/debug_workflow.py --no-llm  # keyword fallback, instant output

LLM traces are written to:  outputs/llm_traces.jsonl
LangSmith (optional):       set LANGCHAIN_TRACING_V2=true and LANGCHAIN_API_KEY in .env
"""

from __future__ import annotations

import json
import logging
import sys
from pathlib import Path

logging.basicConfig(level=logging.WARNING, format="  [%(levelname)s] %(name)s: %(message)s")

# ── make sure the project root is on sys.path ───────────────────────────────
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from app.agents.supervisor_agent import SupervisorAgent
from app.config import get_settings
from app.graph.workflow import build_query_workflow
from app.services.query_service import QueryService
from app.services.schema_service import SchemaService
from app.services.upload_service import UploadService
from app.tools.duckdb_tool import DuckDBTool


# ── tiny sample dataset ─────────────────────────────────────────────────────
SAMPLE_CSV = b"""month,revenue,units
Jan,12000,150
Feb,15000,180
Mar,9500,120
Apr,18000,210
"""

QUESTION = "What is the total revenue?"

# ── set FORCE_NO_LLM=True to always use keyword fallback regardless of Ollama ─
FORCE_NO_LLM = "--no-llm" in sys.argv


def main() -> None:
    settings = get_settings()
    schema_service = SchemaService(settings=settings)
    upload_service = UploadService(settings=settings, schema_service=schema_service)
    duckdb = DuckDBTool.from_settings(settings)

    # ── upload sample data ───────────────────────────────────────────────────
    print("=" * 60)
    print("STEP 1 — Uploading sample CSV")
    print("=" * 60)
    upload_response = upload_service.upload_dataset(
        filename="debug_sample.csv",
        content=SAMPLE_CSV,
        label="Debug sample",
    )
    dataset_id = upload_response.dataset.dataset_id
    print(f"  dataset_id : {dataset_id}")
    print(f"  table_name : {upload_response.schema_profile.table_name}")
    print()

    # ── build service + workflow ─────────────────────────────────────────────
    supervisor = None
    if FORCE_NO_LLM:
        supervisor = SupervisorAgent(llm_client=None)
        llm_status = "FORCED OFF (keyword fallback)"
    else:
        supervisor = None  # QueryService will auto-detect Ollama

    query_service = QueryService(
        settings=settings,
        schema_service=schema_service,
        duckdb_tool=duckdb,
        supervisor_agent=supervisor,
    )

    llm_status = "FORCED OFF (keyword fallback)" if FORCE_NO_LLM else (
        "ONLINE" if query_service.supervisor_agent.llm_client is not None else "OFFLINE (keyword fallback)"
    )
    print(f"  Ollama LLM : {llm_status}")

    # ── LangSmith status ─────────────────────────────────────────────────────
    import os
    ls_key = os.environ.get("LANGSMITH_API_KEY", "")
    ls_tracing = os.environ.get("LANGSMITH_TRACING", "false")
    ls_project = os.environ.get("LANGSMITH_PROJECT", "—")
    if ls_key and ls_tracing == "true":
        print(f"  LangSmith  : ENABLED  project={ls_project!r}")
        print(f"               traces → https://smith.langchain.com/o/traces")
    else:
        print("  LangSmith  : DISABLED (no LANGSMITH_API_KEY or tracing=false)")
    print()

    workflow = build_query_workflow(query_service=query_service)

    # ── initial state ────────────────────────────────────────────────────────
    initial_state = {
        "user_query": QUESTION,
        "dataset_id": str(dataset_id),
        "limit": 5,
        "chart_paths": [],
        "conversation_history": [],
        "errors": [],
        "approval_required": False,
    }

    print("=" * 60)
    print("STEP 2 — Streaming LangGraph nodes")
    print("=" * 60)
    print(f"  Question: {QUESTION!r}")
    print()

    # stream() yields {node_name: state_delta} for every node that runs
    for step in workflow.stream(initial_state):
        for node_name, state_delta in step.items():
            print(f"  ┌─ Node: {node_name}")
            for key, value in state_delta.items():
                formatted = json.dumps(value, indent=4, default=str)
                # indent each line for readability
                indented = "\n".join("  │   " + line for line in formatted.splitlines())
                print(f"  │  [{key}]")
                print(indented)
            print("  └" + "─" * 40)
            print()

    # ── final invoke for clean result ────────────────────────────────────────
    print("=" * 60)
    print("STEP 3 — Final state (invoke)")
    print("=" * 60)
    final = workflow.invoke(initial_state)

    errors = final.get("errors", [])
    if errors:
        print(f"  ERROR: {errors}")
        return

    print(f"  Generated SQL  : {final.get('generated_sql')}")
    sql_result = final.get("sql_result", {})
    print(f"  Columns        : {sql_result.get('columns')}")
    print(f"  Rows           : {sql_result.get('rows')}")
    print(f"  Row count      : {sql_result.get('row_count')}")

    plan = final.get("execution_plan", {})
    print(f"  Intent         : {plan.get('intent')}")
    print(f"  Target columns : {plan.get('target_columns')}")
    print(f"  Explanation    : {plan.get('explanation')}")
    print(f"  Confidence     : {plan.get('confidence')}")
    print()
    print("✓ Workflow completed successfully")

    # ── show LLM trace file location ─────────────────────────────────────────
    trace_file = ROOT / "outputs" / "llm_traces.jsonl"
    if trace_file.exists():
        lines = trace_file.read_text(encoding="utf-8").strip().splitlines()
        last = json.loads(lines[-1]) if lines else None
        print()
        print("=" * 60)
        print(f"LLM TRACE FILE  →  {trace_file}")
        print(f"Total calls logged : {len(lines)}")
        if last:
            print(f"Last call          : model={last['model']}  elapsed={last['elapsed_s']}s")
            print(f"Last prompt (first 120 chars): {last['prompt'][:120]!r}")
            print(f"Last response (first 200 chars): {last['response'][:200]!r}")
    else:
        print()
        print("(No LLM calls made — keyword fallback was used, no trace written)")


if __name__ == "__main__":
    main()
