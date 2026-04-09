<template>
  <div>
    <div v-if="stats" class="p-4 mb-4 bg-primary text-white rounded-3">
      <h4 class="text-white">Welcome back, {{ stats.full_name }}!</h4>
      <p class="mb-0 text-white-50">Here is your placement activity overview.</p>
    </div>

    <div v-if="error" class="alert alert-danger">{{ error }}</div>
    <LoadingSpinner v-if="loading" />
    <template v-else-if="stats">
      <div class="row g-3 mb-4">
        <div class="col-md-3">
          <div class="card h-100 border-primary">
            <div class="card-body">
              <h6 class="text-muted small">Applied</h6>
              <p class="display-6 mb-0">{{ stats.applications_by_status?.pending ?? 0 }}</p>
            </div>
          </div>
        </div>
        <div class="col-md-3">
          <div class="card h-100">
            <div class="card-body">
              <h6 class="text-muted small">Shortlisted</h6>
              <p class="display-6 mb-0">{{ stats.applications_by_status?.shortlisted ?? 0 }}</p>
            </div>
          </div>
        </div>
        <div class="col-md-3">
          <div class="card h-100 border-success">
            <div class="card-body">
              <h6 class="text-muted small">Selected</h6>
              <p class="display-6 mb-0">{{ stats.applications_by_status?.selected ?? 0 }}</p>
            </div>
          </div>
        </div>
        <div class="col-md-3">
          <div class="card h-100">
            <div class="card-body">
              <h6 class="text-muted small">Open drives</h6>
              <p class="display-6 mb-0">{{ stats.open_drives_count }}</p>
            </div>
          </div>
        </div>
      </div>

      <h5 class="mb-3">Quick links</h5>
      <div class="row g-3">
        <div class="col-md-4">
          <RouterLink class="card h-100 text-decoration-none text-body shadow-sm" to="/student/drives">
            <div class="card-body">
              <h6 class="card-title">Browse drives</h6>
              <p class="card-text small text-muted mb-0">Explore open placement drives.</p>
            </div>
          </RouterLink>
        </div>
        <div class="col-md-4">
          <RouterLink class="card h-100 text-decoration-none text-body shadow-sm" to="/student/applications">
            <div class="card-body">
              <h6 class="card-title">My applications</h6>
              <p class="card-text small text-muted mb-0">Track application status.</p>
            </div>
          </RouterLink>
        </div>
        <div class="col-md-4">
          <RouterLink class="card h-100 text-decoration-none text-body shadow-sm" to="/student/profile">
            <div class="card-body">
              <h6 class="card-title">Edit profile</h6>
              <p class="card-text small text-muted mb-0">Update details and resume.</p>
            </div>
          </RouterLink>
        </div>
      </div>

      <div v-if="stats.is_blacklisted" class="alert alert-danger mt-4 mb-0">
        Your account is blacklisted. Contact the placement office.
      </div>
    </template>
  </div>
</template>

<script setup>
import { onMounted, ref } from "vue";
import LoadingSpinner from "../components/LoadingSpinner.vue";
import { apiGet } from "../lib/api";

const stats = ref(null);
const loading = ref(true);
const error = ref("");

onMounted(async () => {
  try {
    const data = await apiGet("/api/student/stats");
    if (!data.ok) throw new Error(data?.error?.message || "Could not load dashboard");
    stats.value = data.data;
  } catch (e) {
    error.value = String(e);
  } finally {
    loading.value = false;
  }
});
</script>
