<template>
  <div>
    <div class="d-flex flex-wrap justify-content-between align-items-center mb-4 gap-2">
      <h4 class="mb-0">My applications</h4>
      <button class="btn btn-outline-success btn-sm" type="button" :disabled="exporting" @click="exportCSV">
        <span v-if="exporting" class="spinner-border spinner-border-sm me-1" />
        <i v-else class="bi bi-download me-1" />
        {{ exporting ? "Exporting…" : "Export CSV" }}
      </button>
    </div>

    <ul class="nav nav-tabs mb-3">
      <li v-for="tab in tabs" :key="tab.key" class="nav-item">
        <a
          class="nav-link"
          :class="{ active: activeTab === tab.key }"
          href="#"
          @click.prevent="activeTab = tab.key"
        >{{ tab.label }}</a>
      </li>
    </ul>

    <div v-if="error" class="alert alert-danger">{{ error }}</div>
    <LoadingSpinner v-if="loading" />
    <template v-else>
      <div class="table-responsive">
        <table class="table table-hover align-middle">
          <thead class="table-light">
            <tr>
              <th>Company</th>
              <th>Drive</th>
              <th>Role</th>
              <th>Applied</th>
              <th>Status</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="a in filtered" :key="a.id">
              <td>{{ a.company_name || "—" }}</td>
              <td>{{ a.drive_title || `Drive #${a.drive_id}` }}</td>
              <td>{{ a.job_role || "—" }}</td>
              <td>{{ formatDate(a.applied_at) }}</td>
              <td><StatusBadge :status="a.status" student-label-for-pending /></td>
            </tr>
            <tr v-if="filtered.length === 0">
              <td colspan="5" class="text-center text-muted py-5">
                <i class="bi bi-inbox fs-1 d-block mb-2" />
                No applications in this tab.
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </template>
  </div>
</template>

<script setup>
import { computed, onMounted, ref } from "vue";
import LoadingSpinner from "../components/LoadingSpinner.vue";
import StatusBadge from "../components/StatusBadge.vue";
import { apiDownloadGet, apiGet } from "../lib/api";
import { useToastStore } from "../stores/toast";
import { formatDate } from "../utils/formatters.js";

const toast = useToastStore();
const items = ref([]);
const loading = ref(true);
const error = ref("");
const activeTab = ref("All");
const exporting = ref(false);
const tabs = [
  { key: "All", label: "All" },
  { key: "pending", label: "Applied" },
  { key: "shortlisted", label: "Shortlisted" },
  { key: "selected", label: "Selected" },
  { key: "rejected", label: "Rejected" },
];

const filtered = computed(() => {
  if (activeTab.value === "All") return items.value;
  return items.value.filter((a) => a.status === activeTab.value);
});

async function load() {
  loading.value = true;
  error.value = "";
  try {
    const data = await apiGet("/api/student/applications");
    if (!data.ok) throw new Error(data?.error?.message || "Failed to load");
    items.value = data.data.items || [];
  } catch (e) {
    error.value = String(e);
  } finally {
    loading.value = false;
  }
}

async function exportCSV() {
  exporting.value = true;
  try {
    const res = await apiDownloadGet("/api/student/applications/export");
    const blob = res.data;
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = "my_applications.csv";
    a.click();
    URL.revokeObjectURL(url);
    toast.show("Download started", "success");
  } catch (e) {
    toast.show(String(e), "danger");
  } finally {
    exporting.value = false;
  }
}

onMounted(load);
</script>
