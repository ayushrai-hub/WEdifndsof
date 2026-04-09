<template>
  <div>
    <h4 class="mb-4">Drive management</h4>
    <div class="row g-2 mb-3">
      <div class="col-md-4">
        <select v-model="statusFilter" class="form-select" @change="load">
          <option value="all">All</option>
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
              <th>Title</th>
              <th>Company</th>
              <th>Role</th>
              <th>Deadline</th>
              <th>Status</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="d in items" :key="d.id">
              <td class="fw-semibold">{{ d.title }}</td>
              <td>{{ d.company_name }}</td>
              <td>{{ d.job_role }}</td>
              <td>{{ formatDate(d.application_deadline) }}</td>
              <td><StatusBadge :status="d.approval_status" /></td>
              <td>
                <template v-if="d.approval_status === 'pending'">
                  <button class="btn btn-sm btn-success me-1" type="button" @click="openModal('approve', d)">Approve</button>
                  <button class="btn btn-sm btn-outline-danger" type="button" @click="openModal('reject', d)">Reject</button>
                </template>
                <button v-else class="btn btn-sm btn-outline-primary" type="button" @click="viewDetail(d)">Details</button>
              </td>
            </tr>
            <tr v-if="items.length === 0">
              <td colspan="6" class="text-center text-muted py-5">
                <i class="bi bi-inbox fs-1 d-block mb-2" />
                No drives.
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </template>

    <ConfirmModal
      v-model="decisionOpen"
      :title="decisionAction === 'approve' ? 'Approve drive' : 'Reject drive'"
      :body="decisionDrive ? decisionDrive.title : ''"
      :confirm-label="decisionAction === 'approve' ? 'Approve' : 'Reject'"
      :confirm-variant="decisionAction === 'approve' ? 'success' : 'danger'"
      @confirm="runDecision"
    />

    <div class="modal fade" ref="detailRef" tabindex="-1">
      <div class="modal-dialog modal-lg modal-dialog-scrollable">
        <div class="modal-content" v-if="detailDrive">
          <div class="modal-header">
            <h5 class="modal-title">{{ detailDrive.title }}</h5>
            <button type="button" class="btn-close" data-bs-dismiss="modal" />
          </div>
          <div class="modal-body">
            <p class="text-muted small mb-2">{{ detailDrive.company_name }} · {{ detailDrive.job_role }}</p>
            <p class="small"><strong>Min CGPA:</strong> {{ detailDrive.min_cgpa }}</p>
            <p class="small"><strong>Branches:</strong> {{ detailDrive.eligible_branches || "—" }}</p>
            <p class="small"><strong>Deadline:</strong> {{ formatDate(detailDrive.application_deadline) }}</p>
            <hr />
            <p class="mb-0" style="white-space: pre-wrap">{{ detailDrive.description }}</p>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { Modal } from "bootstrap";
import { nextTick, onBeforeUnmount, onMounted, ref } from "vue";
import ConfirmModal from "../components/ConfirmModal.vue";
import LoadingSpinner from "../components/LoadingSpinner.vue";
import StatusBadge from "../components/StatusBadge.vue";
import { adminGet, adminPost } from "../lib/adminApi";
import { useToastStore } from "../stores/toast";
import { formatDate } from "../utils/formatters.js";

const toast = useToastStore();
const loading = ref(true);
const items = ref([]);
const statusFilter = ref("all");
const decisionOpen = ref(false);
const decisionAction = ref("approve");
const decisionDrive = ref(null);
const detailDrive = ref(null);
const detailRef = ref(null);
let detailModal;

async function load() {
  loading.value = true;
  try {
    const q = statusFilter.value !== "all" ? `?status=${statusFilter.value}` : "";
    const data = await adminGet(`/api/admin/drives${q}`);
    if (!data.ok) throw new Error(data?.error?.message || "Load failed");
    items.value = data.data.items || [];
  } catch (e) {
    toast.show(String(e), "danger");
  } finally {
    loading.value = false;
  }
}

function openModal(action, d) {
  decisionAction.value = action;
  decisionDrive.value = d;
  decisionOpen.value = true;
}

async function runDecision() {
  const d = decisionDrive.value;
  if (!d) return;
  const res = await adminPost(`/api/admin/drives/${d.id}/decision`, { action: decisionAction.value });
  if (!res.ok) {
    toast.show(res?.error?.message || "Failed", "danger");
    return;
  }
  toast.show("Drive updated", "success");
  await load();
}

async function viewDetail(d) {
  detailDrive.value = d;
  await nextTick();
  if (!detailModal && detailRef.value) {
    detailModal = new Modal(detailRef.value);
  }
  detailModal?.show();
}

onMounted(() => {
  load();
});

onBeforeUnmount(() => detailModal?.dispose());
</script>
