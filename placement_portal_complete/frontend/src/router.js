import { createRouter, createWebHistory } from "vue-router";

import AppShell from "./components/AppShell.vue";
import { getToken, clearToken } from "./lib/api";
import { getAdminToken, clearAdminToken } from "./lib/adminApi";
import { clearUserSession, clearAdminSession } from "./session";

import Health from "./pages/Health.vue";
import Login from "./pages/Login.vue";
import RegisterStudent from "./pages/RegisterStudent.vue";
import RegisterCompany from "./pages/RegisterCompany.vue";
import AdminLogin from "./pages/AdminLogin.vue";
import AdminDashboard from "./pages/AdminDashboard.vue";
import AdminCompanies from "./pages/AdminCompanies.vue";
import AdminStudents from "./pages/AdminStudents.vue";
import AdminDrives from "./pages/AdminDrives.vue";
import AdminApplications from "./pages/AdminApplications.vue";
import StudentDashboard from "./pages/StudentDashboard.vue";
import StudentDrives from "./pages/StudentDrives.vue";
import DriveDetail from "./pages/DriveDetail.vue";
import StudentApplications from "./pages/StudentApplications.vue";
import StudentProfile from "./pages/StudentProfile.vue";
import CompanyDashboard from "./pages/CompanyDashboard.vue";
import CompanyDrives from "./pages/CompanyDrives.vue";
import CreateDrive from "./pages/CreateDrive.vue";
import DriveApplications from "./pages/DriveApplications.vue";

function readUserRole() {
  try {
    const raw = localStorage.getItem("ppa_session_user");
    if (!raw) return null;
    return JSON.parse(raw).role || null;
  } catch {
    return null;
  }
}

const routes = [
  { path: "/", redirect: "/login" },

  {
    path: "/health",
    component: Health,
    meta: { public: true, shell: "none" },
  },

  {
    path: "/login",
    component: Login,
    meta: { public: true, guestUser: true, shell: "none" },
  },
  {
    path: "/register/student",
    component: RegisterStudent,
    meta: { public: true, guestUser: true, shell: "none" },
  },
  {
    path: "/register/company",
    component: RegisterCompany,
    meta: { public: true, guestUser: true, shell: "none" },
  },
  {
    path: "/admin/login",
    component: AdminLogin,
    meta: { public: true, guestAdmin: true, shell: "none" },
  },

  {
    path: "/admin/dashboard",
    component: AdminDashboard,
    meta: { requiresAdmin: true, shell: "admin" },
  },
  {
    path: "/admin/companies",
    component: AdminCompanies,
    meta: { requiresAdmin: true, shell: "admin" },
  },
  {
    path: "/admin/students",
    component: AdminStudents,
    meta: { requiresAdmin: true, shell: "admin" },
  },
  {
    path: "/admin/drives",
    component: AdminDrives,
    meta: { requiresAdmin: true, shell: "admin" },
  },
  {
    path: "/admin/applications",
    component: AdminApplications,
    meta: { requiresAdmin: true, shell: "admin" },
  },
  { path: "/admin", redirect: "/admin/dashboard" },

  {
    path: "/company/dashboard",
    component: CompanyDashboard,
    meta: { requiresCompany: true, shell: "company" },
  },
  {
    path: "/company/drives",
    component: CompanyDrives,
    meta: { requiresCompany: true, shell: "company" },
  },
  {
    path: "/company/drives/create",
    component: CreateDrive,
    meta: { requiresCompany: true, shell: "company" },
  },
  {
    path: "/company/drives/:id/applications",
    component: DriveApplications,
    meta: { requiresCompany: true, shell: "company" },
  },
  { path: "/company", redirect: "/company/dashboard" },

  {
    path: "/student/dashboard",
    component: StudentDashboard,
    meta: { requiresStudent: true, shell: "student" },
  },
  {
    path: "/student/drives",
    component: StudentDrives,
    meta: { requiresStudent: true, shell: "student" },
  },
  {
    path: "/student/drives/:id",
    component: DriveDetail,
    meta: { requiresStudent: true, shell: "student" },
  },
  {
    path: "/student/applications",
    component: StudentApplications,
    meta: { requiresStudent: true, shell: "student" },
  },
  {
    path: "/student/profile",
    component: StudentProfile,
    meta: { requiresStudent: true, shell: "student" },
  },
  { path: "/student", redirect: "/student/dashboard" },

  { path: "/drives", redirect: "/student/drives" },
  { path: "/drives/:id", redirect: (to) => ({ path: `/student/drives/${to.params.id}` }) },

  { path: "/:pathMatch(.*)*", redirect: "/login" },
];

export const router = createRouter({
  history: createWebHistory(),
  routes,
});

function userRole() {
  return readUserRole();
}

router.beforeEach((to) => {
  const adminTok = getAdminToken();
  const userTok = getToken();

  if (to.meta.requiresAdmin) {
    if (!adminTok) return { path: "/admin/login", query: { next: to.fullPath } };
    return true;
  }

  if (to.meta.requiresStudent) {
    if (!userTok) return { path: "/login", query: { next: to.fullPath } };
    if (userRole() !== "student") {
      if (userRole() === "company") return { path: "/company/dashboard" };
      return { path: "/login" };
    }
    return true;
  }

  if (to.meta.requiresCompany) {
    if (!userTok) return { path: "/login", query: { next: to.fullPath } };
    if (userRole() !== "company") {
      if (userRole() === "student") return { path: "/student/dashboard" };
      return { path: "/login" };
    }
    return true;
  }

  if (to.meta.guestUser && userTok) {
    if (userRole() === "company") return { path: "/company/dashboard" };
    if (userRole() === "student") return { path: "/student/dashboard" };
  }

  if (to.meta.guestAdmin && adminTok) {
    return { path: "/admin/dashboard" };
  }

  return true;
});

export function logoutUser() {
  clearToken();
  clearUserSession();
}

export function logoutAdmin() {
  clearAdminToken();
  clearAdminSession();
}

export { AppShell };
