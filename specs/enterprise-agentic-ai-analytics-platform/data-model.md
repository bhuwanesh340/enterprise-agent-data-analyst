# Data Model

## Dataset

**Purpose**: Represents an uploaded CSV or Parquet dataset stored locally.

**Fields**:
- `dataset_id`: Unique identifier for the dataset.
- `name`: Original display name.
- `source_path`: Local filesystem path.
- `file_type`: CSV or Parquet.
- `size_bytes`: Stored file size.
- `created_at`: Upload timestamp.
- `status`: Uploaded, validated, rejected, or archived.

**Validation rules**:
- File type must be CSV or Parquet.
- File size must not exceed configured limits.
- Source path must remain inside the allowed local data directory.

## SchemaProfile

**Purpose**: Captures inferred schema metadata for a dataset.

**Fields**:
- `schema_id`: Unique identifier.
- `dataset_id`: Owning dataset.
- `tables`: Table list or logical table name.
- `columns`: Column metadata including type and nullability.
- `row_count`: Estimated or actual row count.
- `validation_status`: Validated, partial, or failed.
- `discovered_at`: Timestamp of schema inference.

**Relationships**:
- Belongs to one `Dataset`.
- Feeds `QueryRequest` and SQL generation.

**Validation rules**:
- Column names must be normalized consistently.
- Duplicate or ambiguous columns must be flagged.
- Validation status must reflect any schema inference problems.

## QueryRequest

**Purpose**: Describes a user’s natural-language question and execution intent.

**Fields**:
- `request_id`: Unique identifier.
- `user_query`: Original user text.
- `dataset_id`: Target dataset.
- `schema_id`: Schema context used.
- `requested_at`: Timestamp.
- `intent`: Query, analysis, report, or history lookup.
- `status`: Planned, executing, validating, completed, or failed.

**Relationships**:
- Uses `Dataset` and `SchemaProfile`.
- Produces `ExecutionPlan`, `SQLStatement`, and `ConversationRecord`.

## ExecutionPlan

**Purpose**: Captures the workflow selected by the supervisor or planner.

**Fields**:
- `plan_id`: Unique identifier.
- `request_id`: Owning request.
- `steps`: Ordered list of agent/tool steps.
- `selected_agents`: Agents to invoke.
- `approval_required`: Boolean.
- `status`: Draft, approved, running, blocked, or complete.

**Validation rules**:
- Must include validation as a step before answer generation.
- Must mark approval requirements for any high-impact action.

## SQLStatement

**Purpose**: Stores the generated SQL and its safety classification.

**Fields**:
- `sql_id`: Unique identifier.
- `request_id`: Owning request.
- `sql_text`: Generated query text.
- `is_read_only`: Boolean.
- `validation_status`: Valid, rejected, or needs review.
- `execution_time_ms`: Timing metadata.

**Validation rules**:
- Must be read-only unless explicitly approved by a human.
- Must reference only schema-approved columns and tables.
- Must fail validation if it contains destructive statements.

## QueryResult

**Purpose**: Stores the tabular output of a SQL execution.

**Fields**:
- `result_id`: Unique identifier.
- `sql_id`: Source SQL statement.
- `row_count`: Number of returned rows.
- `columns`: Result columns.
- `preview`: Optional small preview.
- `returned_at`: Timestamp.
- `status`: Success or failure.

## AnalysisArtifact

**Purpose**: Stores derived analytical findings.

**Fields**:
- `analysis_id`: Unique identifier.
- `result_id`: Source query result.
- `summary`: Narrative summary.
- `trend_notes`: Trend or anomaly observations.
- `confidence`: High, medium, or low.

## ChartArtifact

**Purpose**: Stores generated chart outputs.

**Fields**:
- `chart_id`: Unique identifier.
- `analysis_id`: Owning analysis.
- `chart_type`: Bar, line, pie, scatter, or histogram.
- `image_path`: Local PNG path.
- `created_at`: Timestamp.

## ReportArtifact

**Purpose**: Stores the final Markdown report.

**Fields**:
- `report_id`: Unique identifier.
- `analysis_id`: Owning analysis.
- `report_path`: Local Markdown path.
- `executive_summary`: Summary section.
- `recommendations`: Recommendations section.
- `created_at`: Timestamp.

## ConversationRecord

**Purpose**: Stores chat history and workflow state for reproducibility.

**Fields**:
- `conversation_id`: Unique identifier.
- `request_id`: Related request.
- `messages`: Ordered message history.
- `state_snapshot`: Workflow snapshot.
- `created_at`: Timestamp.

## AuditRecord

**Purpose**: Captures traceability data for compliance and debugging.

**Fields**:
- `audit_id`: Unique identifier.
- `request_id`: Related request.
- `event_type`: Prompt, tool call, approval, error, or final response.
- `actor`: Agent or system component.
- `payload_ref`: Pointer to the relevant payload or artifact.
- `latency_ms`: Timing metadata.
- `created_at`: Timestamp.

## Relationships Summary

- One `Dataset` can have many `SchemaProfile` revisions over time, but the MVP can start with one active schema per dataset.
- One `QueryRequest` belongs to one dataset and one schema profile.
- One `QueryRequest` produces one `ExecutionPlan` and one or more `SQLStatement` records.
- One `SQLStatement` produces one `QueryResult`.
- One `QueryResult` can produce one `AnalysisArtifact`, one or more `ChartArtifact` records, and one `ReportArtifact`.
- One `QueryRequest` can be associated with one `ConversationRecord` and many `AuditRecord` entries.

## State Transitions

```text
Dataset: uploaded -> validated -> active -> archived
QueryRequest: planned -> executing -> validating -> completed | failed
ExecutionPlan: draft -> approved -> running -> blocked | complete
SQLStatement: drafted -> validated -> executed | rejected
ReportArtifact: drafted -> generated -> reviewed -> archived
```