/**
 * API origin for axios/fetch.
 * - Dev + no VITE_API_BASE_URL: use "" so requests are same-origin and Vite proxies /api → backend.
 * - Otherwise: explicit URL (Docker/production builds).
 */
export function getApiBaseUrl() {
  const env = import.meta.env.VITE_API_BASE_URL;
  if (env) return env.replace(/\/$/, "");
  if (import.meta.env.DEV) return "";
  return "http://127.0.0.1:5002";
}
