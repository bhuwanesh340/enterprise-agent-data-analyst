import { getJson } from "@/api/httpClient";
import type { HistoryResponse } from "@/api/types";

export async function fetchHistory(requestId?: string): Promise<HistoryResponse> {
  if (!requestId) {
    return getJson<HistoryResponse>("/history");
  }
  const encoded = encodeURIComponent(requestId);
  return getJson<HistoryResponse>(`/history?request_id=${encoded}`);
}
