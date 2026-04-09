<template>
  <div>
    <div class="d-flex flex-wrap justify-content-between align-items-center gap-2 mb-4">
      <div>
        <h4 class="mb-0">Drive applications</h4>
        <p class="text-muted small mb-0">Drive #{{ driveId }}</p>
      </div>
      <RouterLink class="btn btn-outline-secondary btn-sm" to="/company/drives">Back</RouterLink>
    </div>

    <div v-if="error" class="alert alert-danger">{{ error }}</div>
    <LoadingSpinner v-if="loading" />
    <template v-else>
      <div class="d-flex flex-wrap gap-2 mb-3">
        <span class="badge bg-secondary">Applied: {{ counts.pending }}</span>
        <span class="badge bg-primary">Shortlisted: {{ counts.shortlisted }}</span>
        <span class="badge bg-success">Selected: {{ counts.selected }}</span>
        <span class="badge bg-danger">Rejected: {{ counts.rejected }}</span>
      </div>
      <div class="table-responsive">
        <table class="table table-hover align-middle">
          <thead class="table-light">
            <tr>
              <th>Student</th>
              <th>Branch</th>
              <th>CGPA</th>
              <th>Applied</th>
              <th>Status</th>
              <th>Update</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="a in items" :key="a.id">
              <td>{{ a.student?.full_name || a.student_id }}</td>
              <td>{{ a.student?.branch || "—" }}</td>
              <td>{{ a.student?.cgpa ?? "—" }}</td>
              <td>{{ formatDate(a.applied_at) }}</td>
              <td><StatusBadge :status="a.status" /></td>
              <td>
                <div class="d-flex gap-1 flex-wrap">
                  <select v-model="a._next" class="form-select form-select-sm" style="max-width: 140px">
                    <option v-for="opt in a._opts" :key="opt" :value="opt">{{ opt }}</option>
                  </select>
                  <button
                    class="btn btn-sm btn-primary"
                    type="button"
                    :disabled="a._next === a.status"
                    @click="update(a)"
                  >
                    Save
                  </button>
                </div>
              </td>
            </tr>
            <tr v-if="items.length === 0">
              <td colspan="6" class="text-center text-muted py-5">No applicants yet.</td>
            </tr>
          </tbody>
        </table>
      </div>
    </template>
  </div>
</template>

<script setup>
import { computed, onMounted, ref, watch } from "vue";
import { useRoute } from "vue-router";
import LoadingSpinner from "../components/LoadingSpinner.vue";
import StatusBadge from "../components/StatusBadge.vue";
import { apiGet, apiPost } from "../lib/api";
import { useToastStore } from "../stores/toast";
import { formatDate } from "../utils/formatters.js";

const route = useRoute();
const toast = useToastStore();
const driveId = ref(route.params.id);
const items = ref([]);
const loading = ref(true);
const error = ref("");

const allowed = {
  pending: ["shortlisted", "rejected"],
  shortlisted: ["selected", "rejected"],
  selected: [],
  rejected: [],
};

const counts = computed(() => {
  const c = { pending: 0, shortlisted: 0, selected: 0, rejected: 0 };
  for (const a of items.value) {
    if (c[a.status] !== undefined) c[a.status] += 1;
  }
  return c;
});

async function load() {
  loading.value = true;
  error.value = "";
  driveId.value = route.params.id;
  try {
    const data = await apiGet(`/api/company/drives/${driveId.value}/applicants`);
    if (!data.ok) throw new Error(data?.error?.message || "Failed to load applicants");
    items.value = (data.data.items || []).map((x) => {
      const opts = allowed[x.status] || [];
      return {
        ...x,
        _next: opts[0] || x.status,
        _opts: opts.length ? opts : [x.status],
      };
    });
  } catch (e) {
    error.value = String(e);
  } finally {
    loading.value = false;
  }
}

async function update(a) {
  const data = await apiPost(`/api/company/applications/${a.id}/status`, {
    status: a._next,
    notes: "",
  });
  if (!data.ok) {
    toast.show(data?.error?.message || "Update failed", "danger");
    return;
  }
  toast.show("Status updated", "success");
  await load();
}

onMounted(load);
watch(() => route.params.id, load);
</script>
