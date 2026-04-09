<template>
  <div class="min-vh-100 d-flex align-items-center justify-content-center bg-primary bg-opacity-10 py-5 px-3">
    <div class="card shadow" style="width: 100%; max-width: 420px">
      <div class="card-header text-center bg-primary text-white py-3">
        <div class="d-flex justify-content-center align-items-center gap-2 mb-1">
          <i class="bi bi-briefcase-fill fs-4" />
          <span class="fw-semibold fs-5">Placement Portal</span>
        </div>
        <p class="small mb-0 text-white-50">Student &amp; company sign in</p>
      </div>
      <div class="card-body p-4">
        <form @submit.prevent="submit" novalidate>
          <div class="mb-3">
            <label class="form-label">Username</label>
            <input
              v-model="username"
              class="form-control"
              :class="{ 'is-invalid': submitted && !username.trim() }"
              autocomplete="username"
            />
            <div class="invalid-feedback">Username is required.</div>
          </div>
          <div class="mb-3">
            <label class="form-label">Password</label>
            <div class="input-group">
              <input
                v-model="password"
                :type="showPw ? 'text' : 'password'"
                class="form-control"
                :class="{ 'is-invalid': submitted && !password }"
                autocomplete="current-password"
              />
              <button class="btn btn-outline-secondary" type="button" tabindex="-1" @click="showPw = !showPw">
                <i :class="showPw ? 'bi bi-eye-slash' : 'bi bi-eye'" />
              </button>
              <div class="invalid-feedback d-block w-100">Password is required.</div>
            </div>
          </div>
          <button class="btn btn-primary w-100" type="submit" :disabled="loading">
            {{ loading ? "Signing in…" : "Sign in" }}
          </button>
          <div v-if="errorMsg" class="alert alert-danger mt-3 mb-0 small">{{ errorMsg }}</div>
        </form>
      </div>
      <div class="card-footer text-center small">
        <RouterLink to="/register/student">Register as student</RouterLink>
        <span class="text-muted mx-1">|</span>
        <RouterLink to="/register/company">Register as company</RouterLink>
        <div class="mt-2 text-muted">
          Admin?
          <RouterLink to="/admin/login">Admin login</RouterLink>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from "vue";
import { useRoute, useRouter } from "vue-router";
import { apiPost, setToken } from "../lib/api";
import { clearAdminToken } from "../lib/adminApi";
import { clearAdminSession, saveUserSession } from "../session";
import { useAuthStore } from "../stores/auth";

const route = useRoute();
const router = useRouter();
const auth = useAuthStore();

const username = ref("");
const password = ref("");
const showPw = ref(false);
const loading = ref(false);
const errorMsg = ref("");
const submitted = ref(false);

async function submit() {
  submitted.value = true;
  errorMsg.value = "";
  if (!username.value.trim() || !password.value) return;

  loading.value = true;
  try {
    const data = await apiPost("/api/auth/login", { username: username.value, password: password.value });
    if (!data?.ok) {
      errorMsg.value = data?.error?.message || "Login failed";
      return;
    }
    clearAdminToken();
    clearAdminSession();
    setToken(data.data.token);
    saveUserSession(data.data.user);
    auth.setUserSession(data.data.token, data.data.user);

    const next = route.query.next;
    const role = data.data.user?.role;
    if (typeof next === "string" && next.startsWith("/") && !next.startsWith("//")) {
      router.replace(next);
      return;
    }
    if (role === "company") router.replace("/company/dashboard");
    else router.replace("/student/dashboard");
  } catch (e) {
    errorMsg.value = String(e);
  } finally {
    loading.value = false;
  }
}
</script>
