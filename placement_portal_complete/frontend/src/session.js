/**
 * Client-side session (UI only). Server always validates JWT on API calls.
 * Never store passwords. User summary is non-sensitive identity + role.
 */

import { reactive } from "vue";

const USER_KEY = "ppa_session_user";
const ADMIN_KEY = "ppa_session_admin";

export const session = reactive({
  user: null,
  admin: null,
});

export function hydrateSession() {
  session.user = loadUserSessionRaw();
  session.admin = loadAdminSessionRaw();
}

function loadUserSessionRaw() {
  try {
    const raw = localStorage.getItem(USER_KEY);
    if (!raw) return null;
    return JSON.parse(raw);
  } catch {
    return null;
  }
}

function loadAdminSessionRaw() {
  try {
    const raw = localStorage.getItem(ADMIN_KEY);
    if (!raw) return null;
    return JSON.parse(raw);
  } catch {
    return null;
  }
}

export function saveUserSession(user) {
  if (!user) {
    localStorage.removeItem(USER_KEY);
    session.user = null;
    return;
  }
  localStorage.setItem(USER_KEY, JSON.stringify(user));
  session.user = user;
}

export function saveAdminSession(admin) {
  if (!admin) {
    localStorage.removeItem(ADMIN_KEY);
    session.admin = null;
    return;
  }
  localStorage.setItem(ADMIN_KEY, JSON.stringify(admin));
  session.admin = admin;
}

export function clearUserSession() {
  localStorage.removeItem(USER_KEY);
  session.user = null;
}

export function clearAdminSession() {
  localStorage.removeItem(ADMIN_KEY);
  session.admin = null;
}
