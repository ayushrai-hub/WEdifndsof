<template>
  <div class="min-vh-100 d-flex align-items-center justify-content-center bg-light py-5 px-3">
    <div class="card shadow-sm" style="width: 100%; max-width: 640px">
      <div class="card-body p-4">
        <h4 class="mb-4">Company registration</h4>
        <form @submit.prevent="submit" novalidate>
          <div class="row g-3">
            <div class="col-12">
              <label class="form-label">Company name <span class="text-danger">*</span></label>
              <input v-model="form.name" class="form-control" :class="fieldClass('name')" required />
            </div>
            <div class="col-md-6">
              <label class="form-label">Username <span class="text-danger">*</span></label>
              <input v-model="form.username" class="form-control" :class="fieldClass('username')" required />
            </div>
            <div class="col-md-6">
              <label class="form-label">HR / contact email <span class="text-danger">*</span></label>
              <input v-model="form.email" type="email" class="form-control" :class="fieldClass('email')" required />
            </div>
            <div class="col-md-6">
              <label class="form-label">Password <span class="text-danger">*</span></label>
              <input
                v-model="form.password"
                type="password"
                minlength="8"
                class="form-control"
                :class="fieldClass('password')"
                required
              />
            </div>
            <div class="col-md-6">
              <label class="form-label">Confirm password <span class="text-danger">*</span></label>
              <input
                v-model="confirmPassword"
                type="password"
                class="form-control"
                :class="{ 'is-invalid': submitted && confirmPassword !== form.password }"
                required
              />
              <div class="invalid-feedback">Must match password</div>
            </div>
            <div class="col-md-6">
              <label class="form-label">Website</label>
              <input v-model="form.website" type="url" class="form-control" placeholder="https://" />
            </div>
            <div class="col-md-6">
              <label class="form-label">Industry</label>
              <input v-model="form.industry" class="form-control" />
            </div>
            <div class="col-12">
              <label class="form-label">Description</label>
              <textarea v-model="form.description" class="form-control" rows="3" />
            </div>
          </div>
          <div class="alert alert-info small mt-3 mb-0">
            Your registration will be reviewed by the admin before you can access the platform.
          </div>
          <button class="btn btn-primary mt-3" type="submit" :disabled="busy">{{ busy ? "Submitting…" : "Register" }}</button>
          <div v-if="errorMsg" class="alert alert-danger small mt-3 mb-0">{{ errorMsg }}</div>
          <div v-if="successMsg" class="alert alert-success small mt-3 mb-0">{{ successMsg }}</div>
        </form>
        <p class="small mt-3 mb-0">
          <RouterLink to="/login">← Back to sign in</RouterLink>
        </p>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from "vue";
import { useRouter } from "vue-router";
import { apiPost } from "../lib/api";

const router = useRouter();
const busy = ref(false);
const submitted = ref(false);
const errorMsg = ref("");
const successMsg = ref("");
const confirmPassword = ref("");

const form = ref({
  username: "",
  email: "",
  password: "",
  name: "",
  description: "",
  website: "",
  industry: "",
});

function fieldClass(name) {
  if (!submitted.value) return "";
  const v = form.value[name];
  if (v === "" || v === null || v === undefined) return "is-invalid";
  return "";
}

async function submit() {
  submitted.value = true;
  errorMsg.value = "";
  if (confirmPassword.value !== form.value.password) return;

  busy.value = true;
  try {
    const body = { ...form.value };
    if (!body.website) delete body.website;
    if (!body.industry) delete body.industry;
    if (!body.description) delete body.description;
    const reg = await apiPost("/api/auth/register/company", body);
    if (!reg?.ok) {
      errorMsg.value = reg?.error?.message || "Registration failed";
      return;
    }
    successMsg.value = "Registered. Redirecting to sign in…";
    setTimeout(() => router.replace("/login"), 2000);
  } catch (e) {
    errorMsg.value = String(e);
  } finally {
    busy.value = false;
  }
}
</script>
