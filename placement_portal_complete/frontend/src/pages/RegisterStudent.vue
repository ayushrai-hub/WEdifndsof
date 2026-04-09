<template>
  <div class="min-vh-100 d-flex align-items-center justify-content-center bg-light py-5 px-3">
    <div class="card shadow-sm" style="width: 100%; max-width: 720px">
      <div class="card-body p-4">
        <h4 class="mb-4">Student registration</h4>
        <form @submit.prevent="submit" novalidate>
          <div class="row g-3">
            <div class="col-md-6">
              <label class="form-label">Full name <span class="text-danger">*</span></label>
              <input v-model="form.full_name" class="form-control" :class="fieldClass('full_name')" required />
              <div class="invalid-feedback">Required</div>
            </div>
            <div class="col-md-6">
              <label class="form-label">Username <span class="text-danger">*</span></label>
              <input v-model="form.username" class="form-control" :class="fieldClass('username')" required />
              <div class="invalid-feedback">Required</div>
            </div>
            <div class="col-md-6">
              <label class="form-label">Email <span class="text-danger">*</span></label>
              <input v-model="form.email" type="email" class="form-control" :class="fieldClass('email')" required />
              <div class="invalid-feedback">Valid email required</div>
            </div>
            <div class="col-md-6">
              <label class="form-label">Roll number <span class="text-danger">*</span></label>
              <input v-model="form.roll_number" class="form-control" :class="fieldClass('roll_number')" required />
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
              <div class="invalid-feedback">Min 8 characters</div>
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
            <div class="col-md-4">
              <label class="form-label">Branch <span class="text-danger">*</span></label>
              <select v-model="form.branch" class="form-select" required>
                <option v-for="b in branches" :key="b" :value="b">{{ b }}</option>
              </select>
            </div>
            <div class="col-md-4">
              <label class="form-label">CGPA <span class="text-danger">*</span></label>
              <input
                v-model.number="form.cgpa"
                type="number"
                min="0"
                max="10"
                step="0.1"
                class="form-control"
                :class="fieldClass('cgpa')"
                required
              />
            </div>
            <div class="col-md-4">
              <label class="form-label">Graduation year <span class="text-danger">*</span></label>
              <input
                v-model.number="form.graduation_year"
                type="number"
                class="form-control"
                :class="fieldClass('graduation_year')"
                required
              />
            </div>
            <div class="col-12">
              <label class="form-label">Phone</label>
              <input
                v-model="form.phone"
                type="tel"
                pattern="[0-9]{10}"
                class="form-control"
                placeholder="10-digit mobile (optional)"
              />
            </div>
          </div>
          <p class="small text-muted mt-3 mb-0">
            Upload your resume after sign-in from your profile page.
          </p>
          <button class="btn btn-primary mt-3" type="submit" :disabled="busy">{{ busy ? "Submitting…" : "Register" }}</button>
          <div v-if="errorMsg" class="alert alert-danger small mt-3 mb-0">{{ errorMsg }}</div>
          <div v-if="successMsg" class="alert alert-success small mt-3 mb-0">{{ successMsg }}</div>
        </form>
        <p class="small mt-3 mb-0">
          Already have an account? <RouterLink to="/login">Sign in</RouterLink>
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

const branches = ["CSE", "ECE", "EE", "ME", "CE", "Other"];

const form = ref({
  username: "",
  email: "",
  password: "",
  full_name: "",
  roll_number: "",
  cgpa: 8,
  branch: "CSE",
  graduation_year: 2027,
  phone: "",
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
  successMsg.value = "";
  if (confirmPassword.value !== form.value.password) return;
  if (form.value.cgpa < 0 || form.value.cgpa > 10) {
    errorMsg.value = "CGPA must be between 0 and 10.";
    return;
  }

  busy.value = true;
  try {
    const body = { ...form.value };
    if (!body.phone) delete body.phone;
    const reg = await apiPost("/api/auth/register/student", body);
    if (!reg?.ok) {
      errorMsg.value = reg?.error?.message || "Registration failed";
      return;
    }
    successMsg.value = "Registration successful. Redirecting to sign in…";
    setTimeout(() => router.replace("/login"), 2000);
  } catch (e) {
    errorMsg.value = String(e);
  } finally {
    busy.value = false;
  }
}
</script>
