<template>
  <div>
    <h4 class="mb-4">Company dashboard</h4>
    <div v-if="me && me.approval_status !== 'approved'" class="alert alert-warning">
      Your company registration is <strong>{{ me.approval_status }}</strong>. Some actions stay unavailable until an admin approves you.
    </div>
    <div v-if="error" class="alert alert-danger">{{ error }}</div>
    <LoadingSpinner v-if="loading" />
    <template v-else-if="stats">
      <p class="text-muted mb-4">
        <strong>{{ stats.company_name }}</strong>
      </p>
      <div class="d-flex justify-content-end mb-3">
        <RouterLink class="btn btn-primary btn-sm" to="/company/drives/create">Create new drive</RouterLink>
      </div>
      <div class="row g-3 mb-4">
        <div class="col-md-3">
          <div class="card h-100 border-primary">
            <div class="card-body">
              <h6 class="text-muted small">Total drives</h6>
              <p class="display-6 mb-0">{{ stats.total_drives }}</p>
            </div>
          </div>
        </div>
        <div class="col-md-3">
          <div class="card h-100">
            <div class="card-body">
              <h6 class="text-muted small">Pending approval</h6>
              <p class="display-6 mb-0">{{ stats.pending_drives }}</p>
            </div>
          </div>
        </div>
        <div class="col-md-3">
          <div class="card h-100">
            <div class="card-body">
              <h6 class="text-muted small">Approved drives</h6>
              <p class="display-6 mb-0">{{ stats.approved_drives }}</p>
            </div>
          </div>
        </div>
        <div class="col-md-3">
          <div class="card h-100 border-success">
            <div class="card-body">
              <h6 class="text-muted small">Applicants</h6>
              <p class="display-6 mb-0">{{ stats.total_applications }}</p>
            </div>
          </div>
        </div>
      </div>
      <h5 class="mb-3">Your drives</h5>
      <div class="table-responsive">
        <table class="table table-sm align-middle">
          <thead class="table-light">
            <tr>
              <th>Title</th>
              <th>Status</th>
              <th>Deadline</th>
              <th />
            </tr>
          </thead>
          <tbody>
            <tr v-for="d in driveRows" :key="d.id">
              <td>{{ d.title }}</td>
              <td><StatusBadge :status="d.approval_status" /></td>
              <td>{{ formatDate(d.application_deadline) }}</td>
              <td>
                <RouterLink class="btn btn-sm btn-outline-primary" :to="`/company/drives/${d.id}/applications`">
                  Applications
                </RouterLink>
              </td>
            </tr>
            <tr v-if="driveRows.length === 0">
              <td colspan="4" class="text-center text-muted py-4">No drives yet.</td>
            </tr>
          </tbody>
        </table>
      </div>
    </template>
  </div>
</template>

<script setup>
import { onMounted, ref } from "vue";
import LoadingSpinner from "../components/LoadingSpinner.vue";
import StatusBadge from "../components/StatusBadge.vue";
import { apiGet } from "../lib/api";
import { formatDate } from "../utils/formatters.js";

const me = ref(null);
const stats = ref(null);
const driveRows = ref([]);
const loading = ref(true);
const error = ref("");

onMounted(async () => {
  loading.value = true;
  error.value = "";
  try {
    const m = await apiGet("/api/company/me");
    if (!m.ok) throw new Error(m?.error?.message || "Could not load company profile");
    me.value = m.data;

    const s = await apiGet("/api/company/stats");
    if (!s.ok) {
      error.value = s?.error?.message || "Could not load stats";
      stats.value = null;
    } else {
      stats.value = s.data;
    }

    const d = await apiGet("/api/company/drives");
    if (d.ok) driveRows.value = d.data.items || [];
  } catch (e) {
    error.value = String(e);
  } finally {
    loading.value = false;
  }
});
</script>
