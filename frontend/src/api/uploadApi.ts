import { postForm } from "@/api/httpClient";
import type { UploadResponse } from "@/api/types";

export async function uploadDataset(file: File, label?: string): Promise<UploadResponse> {
  const formData = new FormData();
  formData.append("file", file);
  if (label) {
    formData.append("label", label);
  }
  return postForm<UploadResponse>("/upload", formData);
}
