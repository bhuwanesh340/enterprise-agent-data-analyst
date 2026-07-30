import { runtimeConfig } from "@/config/runtimeConfig";
import type { ApiError } from "@/api/types";

async function parseResponse<T>(response: Response): Promise<T> {
  if (!response.ok) {
    let message = `Request failed with status ${response.status}`;
    try {
      const payload = await response.json();
      if (payload?.detail) {
        message = String(payload.detail);
      }
    } catch {
      // Ignore parse error and keep fallback message.
    }
    const err: ApiError = { message, status: response.status };
    throw err;
  }

  return (await response.json()) as T;
}

function buildUrl(path: string): string {
  return `${runtimeConfig.apiBaseUrl}${path}`;
}

export async function getJson<T>(path: string): Promise<T> {
  const response = await fetch(buildUrl(path), {
    method: "GET",
    headers: { Accept: "application/json" },
  });
  return parseResponse<T>(response);
}

export async function postJson<T, B>(path: string, body: B): Promise<T> {
  const response = await fetch(buildUrl(path), {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      Accept: "application/json",
    },
    body: JSON.stringify(body),
  });
  return parseResponse<T>(response);
}

export async function postForm<T>(path: string, formData: FormData): Promise<T> {
  const response = await fetch(buildUrl(path), {
    method: "POST",
    body: formData,
  });
  return parseResponse<T>(response);
}
