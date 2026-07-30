import { getJson } from "@/api/httpClient";
import type { SchemaResponse } from "@/api/types";

export async function fetchSchemas(datasetId?: string): Promise<SchemaResponse> {
  if (!datasetId) {
    return getJson<SchemaResponse>("/schema");
  }
  const encoded = encodeURIComponent(datasetId);
  return getJson<SchemaResponse>(`/schema?dataset_id=${encoded}`);
}
