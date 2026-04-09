import axios from "axios";

import { getApiBaseUrl } from "../lib/apiBase";

const adminApi = axios.create({ baseURL: getApiBaseUrl() });

adminApi.interceptors.request.use((config) => {
  const path = (config.url || "").split("?")[0];
  if (path === "/api/admin/auth/login") {
    delete config.headers.Authorization;
    return config;
  }
  const token = localStorage.getItem("ppa_admin_token");
  if (token) config.headers.Authorization = `Bearer ${token}`;
  return config;
});

adminApi.interceptors.response.use(
  (r) => r,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem("ppa_admin_token");
      localStorage.removeItem("ppa_session_admin");
      const p = window.location.pathname || "";
      if (p.startsWith("/admin") && !p.startsWith("/admin/login")) {
        window.location.href = "/admin/login";
      }
    }
    return Promise.reject(error);
  }
);

export default adminApi;
