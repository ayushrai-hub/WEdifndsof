<template>
  <nav class="navbar navbar-expand-lg navbar-dark bg-primary shadow-sm">
    <div class="container-fluid">
      <RouterLink class="navbar-brand d-flex align-items-center gap-2" :to="brandTo">
        <i class="bi bi-briefcase-fill" />
        <span>PlacementPortal</span>
      </RouterLink>

      <button
        class="navbar-toggler"
        type="button"
        data-bs-toggle="offcanvas"
        data-bs-target="#ppaSidebar"
        aria-controls="ppaSidebar"
        aria-label="Toggle navigation"
      />

      <div class="collapse navbar-collapse d-none d-lg-flex">
        <ul class="navbar-nav me-auto mb-2 mb-lg-0">
          <template v-if="variant === 'admin'">
            <li class="nav-item"><RouterLink class="nav-link" to="/admin/dashboard">Dashboard</RouterLink></li>
            <li class="nav-item"><RouterLink class="nav-link" to="/admin/companies">Companies</RouterLink></li>
            <li class="nav-item"><RouterLink class="nav-link" to="/admin/students">Students</RouterLink></li>
            <li class="nav-item"><RouterLink class="nav-link" to="/admin/drives">Drives</RouterLink></li>
            <li class="nav-item"><RouterLink class="nav-link" to="/admin/applications">Applications</RouterLink></li>
          </template>
          <template v-else-if="variant === 'company'">
            <li class="nav-item"><RouterLink class="nav-link" to="/company/dashboard">Dashboard</RouterLink></li>
            <li class="nav-item"><RouterLink class="nav-link" to="/company/drives">My drives</RouterLink></li>
            <li class="nav-item"><RouterLink class="nav-link" to="/company/drives/create">Create drive</RouterLink></li>
          </template>
          <template v-else-if="variant === 'student'">
            <li class="nav-item"><RouterLink class="nav-link" to="/student/dashboard">Dashboard</RouterLink></li>
            <li class="nav-item"><RouterLink class="nav-link" to="/student/drives">Browse drives</RouterLink></li>
            <li class="nav-item"><RouterLink class="nav-link" to="/student/applications">Applications</RouterLink></li>
            <li class="nav-item"><RouterLink class="nav-link" to="/student/profile">Profile</RouterLink></li>
          </template>
        </ul>
        <div class="d-flex align-items-center gap-2">
          <span v-if="hello" class="navbar-text small text-white-50">{{ hello }}</span>
          <button
            v-if="variant === 'admin'"
            type="button"
            class="btn btn-outline-light btn-sm"
            @click="logoutAdmin"
          >
            Logout
          </button>
          <button
            v-else-if="variant === 'company' || variant === 'student'"
            type="button"
            class="btn btn-outline-light btn-sm"
            @click="logoutUser"
          >
            Logout
          </button>
        </div>
      </div>
    </div>
  </nav>
</template>

<script setup>
import { computed } from "vue";
import { useRouter } from "vue-router";
import { session } from "../session";
import { logoutUser as clearUserAuth, logoutAdmin as clearAdminAuth } from "../router";
import { useAuthStore } from "../stores/auth";

defineProps({
  variant: { type: String, default: "guest" },
});

const router = useRouter();
const auth = useAuthStore();

const brandTo = computed(() => {
  if (session.admin) return "/admin/dashboard";
  if (session.user?.role === "company") return "/company/dashboard";
  if (session.user?.role === "student") return "/student/dashboard";
  return "/login";
});

const hello = computed(() => {
  if (session.admin) return `Hello, ${session.admin.username}`;
  if (session.user) return `Hello, ${session.user.username}`;
  return "";
});

function logoutUser() {
  auth.clearUser();
  clearUserAuth();
  router.push("/login");
}

function logoutAdmin() {
  auth.clearAdmin();
  clearAdminAuth();
  router.push("/admin/login");
}
</script>
