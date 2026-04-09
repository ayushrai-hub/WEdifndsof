import { defineStore } from "pinia";
import { session, saveUserSession, clearUserSession, saveAdminSession, clearAdminSession } from "../session";
import { setToken, clearToken, getToken } from "../lib/api";
import { setAdminToken, clearAdminToken, getAdminToken } from "../lib/adminApi";

export const useAuthStore = defineStore("auth", {
  state: () => ({
    userToken: typeof localStorage !== "undefined" ? getToken() : null,
    adminToken: typeof localStorage !== "undefined" ? getAdminToken() : null,
  }),
  getters: {
    isUserAuthenticated: (s) => !!s.userToken,
    isAdminAuthenticated: (s) => !!s.adminToken,
    isStudent: () => session.user?.role === "student",
    isCompany: () => session.user?.role === "company",
    isAdmin: () => !!session.admin,
  },
  actions: {
    setUserSession(token, user) {
      setToken(token);
      this.userToken = token;
      saveUserSession(user);
    },
    clearUser() {
      clearToken();
      this.userToken = null;
      clearUserSession();
    },
    setAdminSession(token, admin) {
      setAdminToken(token);
      this.adminToken = token;
      saveAdminSession(admin);
    },
    clearAdmin() {
      clearAdminToken();
      this.adminToken = null;
      clearAdminSession();
    },
  },
});
