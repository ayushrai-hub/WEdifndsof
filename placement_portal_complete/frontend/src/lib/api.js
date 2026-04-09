import userApi from "../services/api";

function unwrapApiError(e) {
  const payload = e.response?.data;
  if (payload && typeof payload === "object" && "ok" in payload) {
    return payload;
  }
  throw e;
}

export async function apiDownloadGet(path) {
  return userApi.get(path, { responseType: "blob" });
}

const TOKEN_KEY = "ppa_token";

export function setToken(token) {
  localStorage.setItem(TOKEN_KEY, token);
}

export function getToken() {
  return localStorage.getItem(TOKEN_KEY);
}

export function clearToken() {
  localStorage.removeItem(TOKEN_KEY);
}

export async function apiGet(path) {
  try {
    const { data } = await userApi.get(path);
    return data;
  } catch (e) {
    return unwrapApiError(e);
  }
}

export async function apiPost(path, body) {
  try {
    const { data } = await userApi.post(path, body);
    return data;
  } catch (e) {
    return unwrapApiError(e);
  }
}

export async function apiPatch(path, body) {
  try {
    const { data } = await userApi.patch(path, body);
    return data;
  } catch (e) {
    return unwrapApiError(e);
  }
}

export async function apiDelete(path) {
  try {
    const { data } = await userApi.delete(path);
    return data;
  } catch (e) {
    return unwrapApiError(e);
  }
}
