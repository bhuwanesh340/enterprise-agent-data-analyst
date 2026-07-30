import { postJson } from "@/api/httpClient";
import type { QueryRequest, QueryResponse } from "@/api/types";

export async function runQuery(payload: QueryRequest): Promise<QueryResponse> {
  return postJson<QueryResponse, QueryRequest>("/query", payload);
}
