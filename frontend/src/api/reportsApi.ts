import { postJson } from "@/api/httpClient";
import type { ReportGenerationResponse } from "@/api/types";

type ReportRequest = {
  dataset_id: string;
  question: string;
  limit?: number;
};

export async function generateReport(payload: ReportRequest): Promise<ReportGenerationResponse> {
  return postJson<ReportGenerationResponse, ReportRequest>("/reports/generate", payload);
}
