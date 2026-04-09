<template>
  <div>
    <div class="mb-3">
      <RouterLink class="btn btn-link btn-sm px-0" to="/student/drives">← Back to drives</RouterLink>
    </div>
    <div v-if="error" class="alert alert-danger">{{ error }}</div>
    <LoadingSpinner v-if="loading" />
    <div v-else-if="drive" class="card shadow-sm">
      <div class="card-body">
        <h4 class="card-title">{{ drive.title }}</h4>
        <p class="text-muted mb-2">{{ drive.company_name }} · {{ drive.job_role }} · {{ drive.salary_package }}</p>
        <p class="small">Deadline: {{ formatDate(drive.application_deadline) }}</p>
        <p style="white-space: pre-wrap">{{ drive.description }}</p>
        <div v-if="drive.eligibility" class="mb-3">
          <span class="badge" :class="drive.is_eligible ? 'text-bg-success' : 'text-bg-warning'">
            {{ drive.is_eligible ? "Eligible" : "Not eligible" }}
          </span>
          <div v-if="!drive.is_eligible" class="small text-muted mt-1">
            Reasons: {{ (drive.eligibility.reasons || []).join(", ") }}
          </div>
        </div>
        <button
          class="btn btn-primary"
          type="button"
          :disabled="!drive.is_eligible || applying || applied"
          @click="apply"
        >
          {{ applied ? "Applied" : applying ? "Applying…" : "Apply now" }}
        </button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { onMounted, ref, watch } from "vue";
import { useRoute } from "vue-router";
import LoadingSpinner from "../components/LoadingSpinner.vue";
import { apiGet, apiPost } from "../lib/api";
import { useToastStore } from "../stores/toast";
import { formatDate } from "../utils/formatters.js";

const route = useRoute();
const toast = useToastStore();
const drive = ref(null);
const loading = ref(true);
const error = ref("");
const applying = ref(false);
const applied = ref(false);

async function load() {
  loading.value = true;
  error.value = "";
  drive.value = null;
  applied.value = false;
  try {
    const id = route.params.id;
    const data = await apiGet(`/api/drives/${id}`);
    if (!data.ok) throw new Error(data?.error?.message || "Failed to load drive");
    drive.value = data.data;

    const apps = await apiGet("/api/student/applications");
    if (apps.ok) {
      const list = apps.data.items || [];
      applied.value = list.some((a) => a.drive_id === Number(id));
    }
  } catch (e) {
    error.value = String(e);
  } finally {
    loading.value = false;
  }
}

async function apply() {
  applying.value = true;
  try {
    const id = route.params.id;
    const data = await apiPost(`/api/drives/${id}/apply`, {});
    if (!data.ok) {
      toast.show(data?.error?.message || "Apply failed", "danger");
      return;
    }
    applied.value = true;
    toast.show("Application submitted", "success");
  } catch (e) {
    toast.show(String(e), "danger");
  } finally {
    applying.value = false;
  }
}

onMounted(load);
watch(() => route.params.id, load);
</script>
