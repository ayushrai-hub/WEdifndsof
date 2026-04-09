<template>
  <div>
    <h4 class="mb-4">Student management</h4>
    <div class="row g-2 mb-3">
      <div class="col-md-6">
        <input v-model="searchQuery" class="form-control" placeholder="Search name, email, roll…" @input="debouncedLoad" />
      </div>
      <div class="col-md-3">
        <select v-model="branchFilter" class="form-select" @change="load">
          <option value="">All branches</option>
          <option v-for="b in branches" :key="b" :value="b">{{ b }}</option>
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
              <th>Email</th>
              <th>Branch</th>
              <th>CGPA</th>
              <th>Year</th>
              <th>Status</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="s in items" :key="s.id">
              <td>{{ s.full_name }}</td>
              <td class="small">{{ s.email }}</td>
              <td>{{ s.branch }}</td>
              <td>{{ s.cgpa }}</td>
              <td>{{ s.graduation_year }}</td>
              <td>
                <span v-if="s.is_blacklisted" class="badge bg-dark">Blacklisted</span>
                <span v-else-if="s.account_status !== 'active'" class="badge bg-secondary">Inactive</span>
                <span v-else class="badge bg-success">Active</span>
              </td>
              <td>
                <button class="btn btn-sm btn-outline-warning me-1" type="button" @click="toggleBlacklist(s)">
                  {{ s.is_blacklisted ? "Un-blacklist" : "Blacklist" }}
                </button>
                <button class="btn btn-sm btn-outline-secondary" type="button" @click="toggleActive(s)">
                  {{ s.account_status === "active" ? "Deactivate" : "Activate" }}
                </button>
              </td>
            </tr>
            <tr v-if="items.length === 0">
              <td colspan="7" class="text-center text-muted py-5">
                <i class="bi bi-inbox fs-1 d-block mb-2" />
                No students found.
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
import { adminGet, adminPost } from "../lib/adminApi";
import { useToastStore } from "../stores/toast";

const toast = useToastStore();
const loading = ref(true);
const items = ref([]);
const searchQuery = ref("");
const branchFilter = ref("");
const branches = ["CSE", "ECE", "EE", "ME", "CE", "Other"];

let debounceTimer;
function debouncedLoad() {
  clearTimeout(debounceTimer);
  debounceTimer = setTimeout(load, 300);
}

async function load() {
  loading.value = true;
  try {
    const q = new URLSearchParams();
    if (searchQuery.value.trim()) q.set("search", searchQuery.value.trim());
    if (branchFilter.value) q.set("branch", branchFilter.value);
    const data = await adminGet(`/api/admin/students?${q.toString()}`);
    if (!data.ok) throw new Error(data?.error?.message || "Load failed");
    items.value = data.data.items || [];
  } catch (e) {
    toast.show(String(e), "danger");
  } finally {
    loading.value = false;
  }
}

async function toggleBlacklist(s) {
  const res = await adminPost(`/api/admin/students/${s.id}/toggle-blacklist`, {});
  if (!res.ok) {
    toast.show(res?.error?.message || "Failed", "danger");
    return;
  }
  toast.show("Blacklist updated", "success");
  await load();
}

async function toggleActive(s) {
  const res = await adminPost(`/api/admin/students/${s.id}/toggle-active`, {});
  if (!res.ok) {
    toast.show(res?.error?.message || "Failed", "danger");
    return;
  }
  toast.show("Account status updated", "success");
  await load();
}

onMounted(load);
</script>
