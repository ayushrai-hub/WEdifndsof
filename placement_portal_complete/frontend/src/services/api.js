import axios from "axios";

import { getApiBaseUrl } from "../lib/apiBase";

const userApi = axios.create({ baseURL: getApiBaseUrl() });

function isPublicUserApiPath(config) {
  const path = (config.url || "").split("?")[0];
  return (
    path === "/api/health" ||
    path === "/api/auth/login" ||
    path.startsWith("/api/auth/register/")
  );
}

userApi.interceptors.request.use((config) => {
  if (isPublicUserApiPath(config)) {
    delete config.headers.Authorization;
    return config;
  }
  const token = localStorage.getItem("ppa_token");
  if (token) config.headers.Authorization = `Bearer ${token}`;
  return config;
});

userApi.interceptors.response.use(
  (r) => r,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem("ppa_token");
      localStorage.removeItem("ppa_session_user");
      const p = window.location.pathname || "";
      if (!p.startsWith("/login") && !p.startsWith("/register") && !p.startsWith("/admin/login")) {
        window.location.href = "/login";
      }
    }
    return Promise.reject(error);
  }
);

export default userApi;
