<template>
  <div>
    <h4 class="mb-4">Create placement drive</h4>
    <div v-if="me && me.approval_status !== 'approved'" class="alert alert-danger">
      Your company registration is pending admin approval. You cannot create placement drives until approved.
    </div>

    <form @submit.prevent="submit" class="row g-4" :class="{ 'opacity-50': blocked }">
      <div class="col-12 col-lg-6">
        <div class="card shadow-sm">
          <div class="card-header">Job details</div>
          <div class="card-body">
            <div class="mb-3">
              <label class="form-label">Job title <span class="text-danger">*</span></label>
              <input v-model="form.title" class="form-control" required :disabled="blocked" />
            </div>
            <div class="mb-3">
              <label class="form-label">Description <span class="text-danger">*</span></label>
              <textarea v-model="form.description" class="form-control" rows="5" required :disabled="blocked" />
            </div>
            <div class="mb-3">
              <label class="form-label">Job role <span class="text-danger">*</span></label>
              <input v-model="form.job_role" class="form-control" required :disabled="blocked" />
            </div>
            <div class="mb-3">
              <label class="form-label">CTC / package <span class="text-danger">*</span></label>
              <input v-model="form.salary_package" class="form-control" required :disabled="blocked" />
            </div>
            <div class="mb-3">
              <label class="form-label">Location</label>
              <input v-model="form.location" class="form-control" :disabled="blocked" />
            </div>
          </div>
        </div>
      </div>
      <div class="col-12 col-lg-6">
        <div class="card shadow-sm mb-3">
          <div class="card-header">Eligibility</div>
          <div class="card-body">
            <label class="form-label d-block">Eligible branches</label>
            <div class="d-flex flex-wrap gap-2 mb-3">
              <label v-for="b in branchOptions" :key="b" class="form-check">
                <input v-model="branchesSel" class="form-check-input" type="checkbox" :value="b" :disabled="blocked" />
                <span class="form-check-label">{{ b }}</span>
              </label>
            </div>
            <div class="mb-3">
              <label class="form-label">Minimum CGPA</label>
              <input
                v-model.number="form.min_cgpa"
                type="number"
                min="0"
                max="10"
                step="0.1"
                class="form-control"
                :disabled="blocked"
              />
            </div>
          </div>
        </div>
        <div class="card shadow-sm">
          <div class="card-header">Timeline</div>
          <div class="card-body">
            <div class="mb-3">
              <label class="form-label">Application deadline <span class="text-danger">*</span></label>
              <input v-model="deadlineLocal" type="datetime-local" class="form-control" required :disabled="blocked" />
            </div>
            <div class="mb-3">
              <label class="form-label">Expected interview date</label>
              <input v-model="interviewLocal" type="datetime-local" class="form-control" :disabled="blocked" />
            </div>
          </div>
        </div>
      </div>
      <div class="col-12">
        <button class="btn btn-primary" type="submit" :disabled="blocked || busy">
          {{ busy ? "Submitting…" : "Submit drive" }}
        </button>
        <div v-if="err" class="alert alert-danger mt-3 mb-0">{{ err }}</div>
      </div>
    </form>
  </div>
</template>

<script setup>
import { computed, onMounted, ref } from "vue";
import { useRouter } from "vue-router";
import { apiGet, apiPost } from "../lib/api";
import { useToastStore } from "../stores/toast";

const router = useRouter();
const toast = useToastStore();
const me = ref(null);
const busy = ref(false);
const err = ref("");
const branchOptions = ["CSE", "ECE", "EE", "ME", "CE", "All"];
const branchesSel = ref([]);
const deadlineLocal = ref("");
const interviewLocal = ref("");

const form = ref({
  title: "",
  description: "",
  job_role: "",
  salary_package: "",
  location: "",
  min_cgpa: 0,
});

const blocked = computed(() => me.value && me.value.approval_status !== "approved");

async function loadMe() {
  const m = await apiGet("/api/company/me");
  if (m.ok) me.value = m.data;
}

function toIso(localStr) {
  if (!localStr) return null;
  const d = new Date(localStr);
  return Number.isNaN(d.getTime()) ? null : d.toISOString();
}

async function submit() {
  err.value = "";
  if (blocked.value) return;
  busy.value = true;
  try {
    const application_deadline = toIso(deadlineLocal.value);
    if (!application_deadline) {
      err.value = "Invalid deadline.";
      return;
    }
    const payload = {
      ...form.value,
      application_deadline,
      eligible_branches: branchesSel.value.length ? branchesSel.value : undefined,
    };
    const drive_date = toIso(interviewLocal.value);
    if (drive_date) payload.drive_date = drive_date;

    const data = await apiPost("/api/company/drives", payload);
    if (!data.ok) {
      err.value = data?.error?.message || "Create failed";
      return;
    }
    toast.show("Drive submitted for approval", "success");
    router.push("/company/drives");
  } catch (e) {
    err.value = String(e);
  } finally {
    busy.value = false;
  }
}

onMounted(loadMe);
</script>
