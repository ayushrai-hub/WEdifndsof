<template>
  <div class="min-vh-100 d-flex align-items-center justify-content-center bg-dark bg-opacity-10 py-5 px-3">
    <div class="card shadow" style="width: 100%; max-width: 400px">
      <div class="card-header text-center">
        <i class="bi bi-shield-lock-fill me-1" />
        Admin sign in
      </div>
      <div class="card-body p-4">
        <form @submit.prevent="submit">
          <div class="mb-3">
            <label class="form-label">Username</label>
            <input v-model="username" class="form-control" autocomplete="username" />
          </div>
          <div class="mb-3">
            <label class="form-label">Password</label>
            <input v-model="password" type="password" class="form-control" autocomplete="current-password" />
          </div>
          <button class="btn btn-dark w-100" type="submit" :disabled="loading">
            {{ loading ? "Signing in…" : "Sign in" }}
          </button>
          <div v-if="errorMsg" class="alert alert-danger mt-3 mb-0 small">{{ errorMsg }}</div>
        </form>
        <p class="small text-muted mt-3 mb-0">
          <RouterLink to="/login">← User login</RouterLink>
        </p>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from "vue";
import { useRoute, useRouter } from "vue-router";
import { adminPost, setAdminToken } from "../lib/adminApi";
import { clearToken } from "../lib/api";
import { clearUserSession, saveAdminSession } from "../session";
import { useAuthStore } from "../stores/auth";

const route = useRoute();
const router = useRouter();
const auth = useAuthStore();

const username = ref("");
const password = ref("");
const loading = ref(false);
const errorMsg = ref("");

async function submit() {
  loading.value = true;
  errorMsg.value = "";
  try {
    const data = await adminPost("/api/admin/auth/login", { username: username.value, password: password.value });
    if (!data?.ok) {
      errorMsg.value = data?.error?.message || "Login failed";
      return;
    }
    clearToken();
    clearUserSession();
    setAdminToken(data.data.token);
    saveAdminSession(data.data.admin);
    auth.setAdminSession(data.data.token, data.data.admin);

    const next = route.query.next;
    if (typeof next === "string" && next.startsWith("/") && !next.startsWith("//")) {
      router.replace(next);
      return;
    }
    router.replace("/admin/dashboard");
  } catch (e) {
    errorMsg.value = String(e);
  } finally {
    loading.value = false;
  }
}
</script>
