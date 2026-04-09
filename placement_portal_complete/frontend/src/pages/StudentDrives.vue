<template>
  <div>
    <h4 class="mb-4">Browse placement drives</h4>
    <div class="row g-2 mb-4">
      <div class="col-md-5">
        <input
          v-model="searchQuery"
          class="form-control"
          placeholder="Search by company or job title…"
          @input="debouncedSearch"
        />
      </div>
      <div class="col-md-2">
        <select v-model="branchFilter" class="form-select">
          <option value="">All branches</option>
          <option v-for="b in branches" :key="b" :value="b">{{ b }}</option>
        </select>
      </div>
      <div class="col-md-2">
        <input
          v-model.number="cgpaFilter"
          type="number"
          min="0"
          max="10"
          step="0.1"
          class="form-control"
          placeholder="Min CGPA"
        />
      </div>
      <div class="col-md-3">
        <select v-model="deadlineFilter" class="form-select">
          <option value="">All deadlines</option>
          <option value="today">Closing today</option>
          <option value="week">This week</option>
          <option value="month">This month</option>
        </select>
      </div>
    </div>

    <LoadingSpinner v-if="loading" />
    <template v-else>
      <div class="row row-cols-1 row-cols-md-2 row-cols-xl-3 g-4">
        <div v-for="drive in filteredDrives" :key="drive.id" class="col">
          <div class="card h-100 shadow-sm">
            <div class="card-header d-flex justify-content-between align-items-center">
              <strong>{{ drive.company_name || "Company" }}</strong>
              <span class="badge bg-primary">{{ drive.job_role }}</span>
            </div>
            <div class="card-body">
              <h6 class="card-title">{{ drive.title }}</h6>
              <p class="card-text text-muted small text-clamp">{{ drive.description || "—" }}</p>
              <div class="d-flex flex-wrap gap-1 mt-2">
                <span v-if="drive.eligible_branches" class="badge bg-light text-dark border">{{ drive.eligible_branches }}</span>
                <span class="badge bg-light text-dark border">CGPA ≥ {{ drive.min_cgpa }}</span>
              </div>
            </div>
            <div class="card-footer d-flex justify-content-between align-items-center">
              <small class="text-muted">
                <i class="bi bi-calendar3" /> {{ formatDate(drive.application_deadline) }}
              </small>
              <RouterLink class="btn btn-sm btn-primary" :to="`/student/drives/${drive.id}`">View / apply</RouterLink>
            </div>
          </div>
        </div>
      </div>
      <div v-if="filteredDrives.length === 0" class="text-center py-5 text-muted">
        <i class="bi bi-inbox fs-1 d-block mb-2" />
        <p class="mb-0">No drives match your filters.</p>
      </div>
    </template>
  </div>
</template>

<script setup>
import { computed, onMounted, ref } from "vue";
import LoadingSpinner from "../components/LoadingSpinner.vue";
import { apiGet } from "../lib/api";
import { formatDate } from "../utils/formatters.js";

const items = ref([]);
const loading = ref(true);
const searchQuery = ref("");
const branchFilter = ref("");
const cgpaFilter = ref(null);
const deadlineFilter = ref("");
const branches = ["CSE", "ECE", "EE", "ME", "CE", "Other"];

let debounceTimer;
function debouncedSearch() {
  clearTimeout(debounceTimer);
  debounceTimer = setTimeout(loadList, 350);
}

async function loadList() {
  loading.value = true;
  try {
    const q = searchQuery.value.trim() ? `?search=${encodeURIComponent(searchQuery.value.trim())}` : "";
    const data = await apiGet(`/api/drives${q}`);
    if (data.ok) items.value = data.data.items || [];
  } finally {
    loading.value = false;
  }
}

function inDeadlineRange(iso) {
  if (!deadlineFilter.value || !iso) return true;
  const d = new Date(iso);
  const now = new Date();
  const endOfToday = new Date(now.getFullYear(), now.getMonth(), now.getDate(), 23, 59, 59);
  if (deadlineFilter.value === "today") return d <= endOfToday && d >= new Date(now.getFullYear(), now.getMonth(), now.getDate());
  const weekEnd = new Date(now);
  weekEnd.setDate(weekEnd.getDate() + 7);
  if (deadlineFilter.value === "week") return d <= weekEnd && d >= now;
  const monthEnd = new Date(now);
  monthEnd.setMonth(monthEnd.getMonth() + 1);
  if (deadlineFilter.value === "month") return d <= monthEnd && d >= now;
  return true;
}

const filteredDrives = computed(() => {
  return items.value.filter((drive) => {
    if (branchFilter.value) {
      const eb = drive.eligible_branches || "";
      if (!eb.includes(branchFilter.value) && !eb.includes("All")) return false;
    }
    if (cgpaFilter.value != null && cgpaFilter.value !== "" && drive.min_cgpa > cgpaFilter.value) return false;
    if (!inDeadlineRange(drive.application_deadline)) return false;
    return true;
  });
});

onMounted(loadList);
</script>

<style scoped>
.text-clamp {
  overflow: hidden;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
}
</style>
