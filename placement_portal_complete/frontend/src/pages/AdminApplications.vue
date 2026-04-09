<template>
  <div>
    <h4 class="mb-4">All applications</h4>
    <div class="row g-2 mb-3">
      <div class="col-md-4">
        <select v-model="statusFilter" class="form-select" @change="onFilterChange">
          <option value="all">All status</option>
          <option value="pending">Pending</option>
          <option value="shortlisted">Shortlisted</option>
          <option value="selected">Selected</option>
          <option value="rejected">Rejected</option>
        </select>
      </div>
    </div>

    <LoadingSpinner v-if="loading" />
    <template v-else>
      <div class="table-responsive">
        <table class="table table-hover align-middle">
          <thead class="table-light">
            <tr>
              <th>Student</th>
              <th>Drive</th>
              <th>Company</th>
              <th>Applied</th>
              <th>Status</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="a in items" :key="a.id">
              <td>{{ a.student_name }}</td>
              <td>{{ a.drive_title }}</td>
              <td>{{ a.company_name }}</td>
              <td>{{ formatDate(a.applied_at) }}</td>
              <td><StatusBadge :status="a.status" /></td>
            </tr>
            <tr v-if="items.length === 0">
              <td colspan="5" class="text-center text-muted py-5">
                <i class="bi bi-inbox fs-1 d-block mb-2" />
                No applications.
              </td>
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
import { adminGet } from "../lib/adminApi";
import { useToastStore } from "../stores/toast";
import { formatDate } from "../utils/formatters.js";

const toast = useToastStore();
const loading = ref(true);
const items = ref([]);
const statusFilter = ref("all");

async function load() {
  loading.value = true;
  try {
    const q = statusFilter.value !== "all" ? `?status=${statusFilter.value}&limit=200` : "?limit=200";
    const data = await adminGet(`/api/admin/applications${q}`);
    if (!data.ok) throw new Error(data?.error?.message || "Load failed");
    items.value = data.data.items || [];
  } catch (e) {
    toast.show(String(e), "danger");
  } finally {
    loading.value = false;
  }
}

function onFilterChange() {
  load();
}

onMounted(load);
</script>
