type RuntimeConfig = {
  apiBaseUrl: string;
};

function normalizeBaseUrl(url: string | undefined): string {
  if (!url || url.trim().length === 0) {
    return "/api";
  }
  return url.replace(/\/$/, "");
}

export const runtimeConfig: RuntimeConfig = {
  apiBaseUrl: normalizeBaseUrl(import.meta.env.VITE_API_BASE_URL),
};
