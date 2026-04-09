<template>
  <div>
    <div class="d-flex flex-wrap justify-content-between align-items-center mb-4 gap-2">
      <h4 class="mb-0">My drives</h4>
      <div class="d-flex gap-2">
        <RouterLink class="btn btn-primary btn-sm" to="/company/drives/create">Create drive</RouterLink>
        <button class="btn btn-outline-secondary btn-sm" type="button" :disabled="loading" @click="load">Refresh</button>
      </div>
    </div>

    <div v-if="error" class="alert alert-danger">{{ error }}</div>
    <LoadingSpinner v-if="loading" />
    <template v-else>
      <div class="table-responsive">
        <table class="table table-hover align-middle">
          <thead class="table-light">
            <tr>
              <th>Title</th>
              <th>Role</th>
              <th>Deadline</th>
              <th>Status</th>
              <th />
            </tr>
          </thead>
          <tbody>
            <tr v-for="d in items" :key="d.id">
              <td class="fw-semibold">{{ d.title }}</td>
              <td>{{ d.job_role }}</td>
              <td>{{ formatDate(d.application_deadline) }}</td>
              <td><StatusBadge :status="d.approval_status" /></td>
              <td>
                <RouterLink class="btn btn-sm btn-outline-primary" :to="`/company/drives/${d.id}/applications`">
                  View applications
                </RouterLink>
              </td>
            </tr>
            <tr v-if="items.length === 0">
              <td colspan="5" class="text-center text-muted py-5">
                <i class="bi bi-inbox fs-1 d-block mb-2" />
                No drives yet. Create one to get started.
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
import { apiGet } from "../lib/api";
import { formatDate } from "../utils/formatters.js";

const items = ref([]);
const loading = ref(true);
const error = ref("");

async function load() {
  loading.value = true;
  error.value = "";
  try {
    const data = await apiGet("/api/company/drives");
    if (!data.ok) throw new Error(data?.error?.message || "Failed to load drives");
    items.value = data.data.items || [];
  } catch (e) {
    error.value = String(e);
  } finally {
    loading.value = false;
  }
}

onMounted(load);
</script>
