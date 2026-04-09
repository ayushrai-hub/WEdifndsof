<template>
  <div>
    <h4 class="mb-4">Admin dashboard</h4>
    <div class="d-flex justify-content-end mb-3">
      <button class="btn btn-outline-secondary btn-sm" type="button" :disabled="loading" @click="loadAll">Refresh</button>
    </div>

    <div v-if="error" class="alert alert-danger">{{ error }}</div>
    <LoadingSpinner v-if="loading" />
    <template v-else>
      <div class="row g-3 mb-4">
        <div class="col-12 col-sm-6 col-xl-3">
          <div class="card text-white bg-primary">
            <div class="card-body">
              <div class="d-flex justify-content-between align-items-center">
                <div>
                  <p class="card-text text-white-50 mb-1 small">Total students</p>
                  <h3 class="mb-0">{{ stats.total_students }}</h3>
                </div>
                <i class="bi bi-people-fill fs-1 opacity-50" />
              </div>
            </div>
          </div>
        </div>
        <div class="col-12 col-sm-6 col-xl-3">
          <div class="card text-white bg-success">
            <div class="card-body">
              <div class="d-flex justify-content-between align-items-center">
                <div>
                  <p class="card-text text-white-50 mb-1 small">Companies</p>
                  <h3 class="mb-0">{{ stats.total_companies }}</h3>
                </div>
                <i class="bi bi-building fs-1 opacity-50" />
              </div>
            </div>
          </div>
        </div>
        <div class="col-12 col-sm-6 col-xl-3">
          <div class="card bg-warning">
            <div class="card-body">
              <div class="d-flex justify-content-between align-items-center">
                <div>
                  <p class="card-text text-dark opacity-75 mb-1 small">Drives</p>
                  <h3 class="mb-0">{{ stats.total_drives }}</h3>
                </div>
                <i class="bi bi-briefcase-fill fs-1 opacity-50" />
              </div>
            </div>
          </div>
        </div>
        <div class="col-12 col-sm-6 col-xl-3">
          <div class="card bg-info text-dark">
            <div class="card-body">
              <div class="d-flex justify-content-between align-items-center">
                <div>
                  <p class="card-text opacity-75 mb-1 small">Applications</p>
                  <h3 class="mb-0">{{ stats.total_applications }}</h3>
                </div>
                <i class="bi bi-file-earmark-text-fill fs-1 opacity-50" />
              </div>
            </div>
          </div>
        </div>
      </div>

      <div class="row g-4 mb-4">
        <div class="col-lg-7">
          <div class="card shadow-sm h-100">
            <div class="card-body">
              <h6 class="card-title">Drives created (last 6 months)</h6>
              <Bar v-if="barReady" :data="barData" :options="barOptions" />
            </div>
          </div>
        </div>
        <div class="col-lg-5">
          <div class="card shadow-sm h-100">
            <div class="card-body">
              <h6 class="card-title">Application status</h6>
              <Doughnut v-if="donutReady" :data="donutData" :options="donutOptions" />
            </div>
          </div>
        </div>
      </div>

      <h5 class="mb-3">Recent applications</h5>
      <div class="table-responsive">
        <table class="table table-hover align-middle">
          <thead class="table-light">
            <tr>
              <th>Student</th>
              <th>Company</th>
              <th>Drive</th>
              <th>Status</th>
              <th>Date</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="app in recentApplications" :key="app.id">
              <td>{{ app.student_name }}</td>
              <td>{{ app.company_name }}</td>
              <td>{{ app.drive_title }}</td>
              <td><StatusBadge :status="app.status" /></td>
              <td>{{ formatDate(app.applied_at) }}</td>
            </tr>
            <tr v-if="recentApplications.length === 0">
              <td colspan="5" class="text-center text-muted py-4">No applications yet.</td>
            </tr>
          </tbody>
        </table>
      </div>
    </template>
  </div>
</template>

<script setup>
import { ArcElement, BarElement, CategoryScale, Chart as ChartJS, Legend, LinearScale, Title, Tooltip } from "chart.js";
import { computed, onMounted, ref } from "vue";
import { Bar, Doughnut } from "vue-chartjs";
import LoadingSpinner from "../components/LoadingSpinner.vue";
import StatusBadge from "../components/StatusBadge.vue";
import { adminGet } from "../lib/adminApi";
import { formatDate } from "../utils/formatters.js";

ChartJS.register(Title, Tooltip, Legend, BarElement, CategoryScale, LinearScale, ArcElement);

const loading = ref(true);
const error = ref("");
const stats = ref({
  total_students: 0,
  total_companies: 0,
  total_drives: 0,
  total_applications: 0,
  applications_by_status: {},
  drives_by_month_labels: [],
  drives_by_month_counts: [],
});
const recentApplications = ref([]);

const barReady = computed(
  () => (stats.value.drives_by_month_labels || []).length > 0
);
const barData = computed(() => ({
  labels: stats.value.drives_by_month_labels || [],
  datasets: [
    {
      label: "Drives",
      backgroundColor: "rgba(26, 86, 168, 0.7)",
      data: stats.value.drives_by_month_counts || [],
    },
  ],
}));
const barOptions = { responsive: true, plugins: { legend: { display: false } } };

const donutReady = computed(
  () => (stats.value.total_applications || 0) > 0 && Object.keys(stats.value.applications_by_status || {}).length > 0
);
const donutData = computed(() => {
  const m = stats.value.applications_by_status || {};
  const labels = Object.keys(m);
  return {
    labels,
    datasets: [
      {
        backgroundColor: ["#ffc107", "#0d6efd", "#198754", "#dc3545", "#6c757d"],
        data: labels.map((k) => m[k]),
      },
    ],
  };
});
const donutOptions = { responsive: true, plugins: { legend: { position: "bottom" } } };

async function loadAll() {
  loading.value = true;
  error.value = "";
  try {
    const s = await adminGet("/api/admin/stats");
    if (!s.ok) throw new Error(s?.error?.message || "Failed to load stats");
    stats.value = { ...stats.value, ...s.data };

    const a = await adminGet("/api/admin/applications?limit=10");
    if (!a.ok) throw new Error(a?.error?.message || "Failed to load applications");
    recentApplications.value = a.data.items || [];
  } catch (e) {
    error.value = String(e);
  } finally {
    loading.value = false;
  }
}

onMounted(loadAll);
</script>
