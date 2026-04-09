<template>
  <div>
    <h4 class="mb-4">Company management</h4>
    <div class="row g-2 mb-3">
      <div class="col-md-6">
        <input
          v-model="searchQuery"
          class="form-control"
          placeholder="Search by name…"
          @input="debouncedLoad"
        />
      </div>
      <div class="col-md-3">
        <select v-model="statusFilter" class="form-select" @change="load">
          <option value="all">All status</option>
          <option value="pending">Pending</option>
          <option value="approved">Approved</option>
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
              <th>Name</th>
              <th>Status</th>
              <th>Registered</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="c in items" :key="c.id">
              <td class="fw-semibold">{{ c.name }}</td>
              <td><StatusBadge :status="c.approval_status" /></td>
              <td>{{ formatDate(c.created_at) }}</td>
              <td>
                <template v-if="c.approval_status === 'pending'">
                  <button class="btn btn-sm btn-success me-1" type="button" @click="openConfirm('approve', c)">Approve</button>
                  <button class="btn btn-sm btn-outline-danger" type="button" @click="openConfirm('reject', c)">Reject</button>
                </template>
                <span v-else class="text-muted small">—</span>
              </td>
            </tr>
            <tr v-if="items.length === 0">
              <td colspan="4" class="text-center text-muted py-5">
                <i class="bi bi-inbox fs-1 d-block mb-2" />
                No companies match your filters.
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </template>

    <ConfirmModal
      v-model="modalOpen"
      :title="modalTitle"
      :body="modalBody"
      :confirm-label="modalAction === 'approve' ? 'Approve' : 'Reject'"
      :confirm-variant="modalAction === 'approve' ? 'success' : 'danger'"
      @confirm="runDecision"
    />
  </div>
</template>

<script setup>
import { computed, onMounted, ref } from "vue";
import ConfirmModal from "../components/ConfirmModal.vue";
import LoadingSpinner from "../components/LoadingSpinner.vue";
import StatusBadge from "../components/StatusBadge.vue";
import { adminGet, adminPost } from "../lib/adminApi";
import { useToastStore } from "../stores/toast";
import { formatDate } from "../utils/formatters.js";

const toast = useToastStore();
const loading = ref(true);
const items = ref([]);
const searchQuery = ref("");
const statusFilter = ref("all");
const modalOpen = ref(false);
const modalAction = ref("approve");
const targetCompany = ref(null);

let debounceTimer;
function debouncedLoad() {
  clearTimeout(debounceTimer);
  debounceTimer = setTimeout(load, 300);
}

const modalTitle = computed(() => (modalAction.value === "approve" ? "Approve company" : "Reject company"));
const modalBody = computed(() =>
  targetCompany.value ? `Company: ${targetCompany.value.name}` : ""
);

function openConfirm(action, company) {
  modalAction.value = action;
  targetCompany.value = company;
  modalOpen.value = true;
}

async function load() {
  loading.value = true;
  try {
    const q = new URLSearchParams();
    if (statusFilter.value !== "all") q.set("status", statusFilter.value);
    if (searchQuery.value.trim()) q.set("search", searchQuery.value.trim());
    const path = `/api/admin/companies?${q.toString()}`;
    const data = await adminGet(path);
    if (!data.ok) throw new Error(data?.error?.message || "Load failed");
    items.value = data.data.items || [];
  } catch (e) {
    toast.show(String(e), "danger");
  } finally {
    loading.value = false;
  }
}

async function runDecision() {
  const c = targetCompany.value;
  if (!c) return;
  const res = await adminPost(`/api/admin/companies/${c.id}/decision`, { action: modalAction.value });
  if (!res.ok) {
    toast.show(res?.error?.message || "Update failed", "danger");
    return;
  }
  toast.show("Company updated", "success");
  await load();
}

onMounted(load);
</script>
