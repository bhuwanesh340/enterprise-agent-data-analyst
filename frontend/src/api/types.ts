export type ApiError = {
  message: string;
  status?: number;
};

export type SchemaField = {
  name: string;
  data_type: string;
  nullable: boolean;
};

export type SchemaProfile = {
  schema_id: string;
  dataset_id: string;
  table_name: string;
  file_type: "csv" | "parquet";
  row_count: number;
  columns: SchemaField[];
  validation_status: "validated" | "partial" | "failed";
  discovered_at: string;
};

export type DatasetRecord = {
  dataset_id: string;
  name: string;
  original_filename: string;
  file_type: "csv" | "parquet";
  source_path: string;
  size_bytes: number;
  uploaded_at: string;
  status: "uploaded" | "validated" | "rejected" | "archived";
  active_schema_id: string | null;
  table_name: string;
};

export type UploadResponse = {
  dataset: DatasetRecord;
  schema_profile: SchemaProfile;
};

export type SchemaResponse = {
  schemas: SchemaProfile[];
};

export type QueryRequest = {
  dataset_id: string;
  question: string;
  limit?: number;
};

export type QueryPlan = {
  dataset_id: string;
  dataset_name: string;
  table_name: string;
  question: string;
  intent: "aggregate" | "count" | "preview" | "ranked_preview" | "stats" | "filter";
  target_columns: string[];
  sql: string;
  explanation: string;
  confidence: number;
};

export type QueryResult = {
  columns: string[];
  rows: Record<string, unknown>[];
  row_count: number;
};

export type QueryResponse = {
  dataset_id: string;
  question: string;
  plan: QueryPlan;
  validation_status: "validated" | "rejected";
  validation_reason: string;
  result: QueryResult;
  request_id: string | null;
};

export type ReportArtifact = {
  report_id: string;
  analysis_id: string;
  report_path: string;
  executive_summary: string;
  recommendations: string[];
  markdown: string;
  created_at: string;
};

export type ChartArtifact = {
  chart_id: string;
  analysis_id: string;
  chart_type: "bar" | "line" | "table";
  image_path: string;
  created_at: string;
};

export type AnalysisArtifact = {
  analysis_id: string;
  dataset_id: string;
  question: string;
  summary: string;
  trend_notes: string[];
  confidence: "high" | "medium" | "low";
  created_at: string;
};

export type ReportGenerationResponse = {
  query: QueryResponse;
  analysis: AnalysisArtifact;
  chart: ChartArtifact;
  report: ReportArtifact;
};

export type HistoryConversation = {
  request_id: string;
  dataset_id: string;
  question: string;
  status: "completed" | "failed";
  query_sql: string;
  result_row_count: number;
  report_path: string | null;
  chart_path: string | null;
  created_at: string;
};

export type HistoryEntry = {
  conversation: HistoryConversation;
  state_snapshot: Record<string, unknown> | null;
  audit_events: Array<{
    timestamp: string;
    event_type: string;
    actor: string;
    payload: Record<string, unknown>;
    request_id: string | null;
    latency_ms: number | null;
  }>;
};

export type HistoryResponse = {
  entries: HistoryEntry[];
};
