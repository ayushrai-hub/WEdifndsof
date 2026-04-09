import adminApi from "../services/adminApiClient";

function unwrapApiError(e) {
  const payload = e.response?.data;
  if (payload && typeof payload === "object" && "ok" in payload) {
    return payload;
  }
  throw e;
}

const ADMIN_TOKEN_KEY = "ppa_admin_token";

export function setAdminToken(token) {
  localStorage.setItem(ADMIN_TOKEN_KEY, token);
}

export function getAdminToken() {
  return localStorage.getItem(ADMIN_TOKEN_KEY);
}

export function clearAdminToken() {
  localStorage.removeItem(ADMIN_TOKEN_KEY);
}

export async function adminPost(path, body) {
  try {
    const { data } = await adminApi.post(path, body);
    return data;
  } catch (e) {
    return unwrapApiError(e);
  }
}

export async function adminGet(path) {
  try {
    const { data } = await adminApi.get(path);
    return data;
  } catch (e) {
    return unwrapApiError(e);
  }
}
