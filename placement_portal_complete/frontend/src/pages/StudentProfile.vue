<template>
  <div>
    <h4 class="mb-4">My profile</h4>
    <div class="row g-4">
      <div class="col-md-4">
        <div class="card text-center shadow-sm">
          <div class="card-body">
            <div
              class="rounded-circle bg-primary text-white d-inline-flex align-items-center justify-content-center mb-3"
              style="width: 80px; height: 80px; font-size: 2rem"
            >
              {{ initials }}
            </div>
            <h5 class="card-title">{{ p?.full_name || "…" }}</h5>
            <p class="text-muted small mb-2">{{ session.user?.username }}</p>
            <div class="d-flex justify-content-center gap-2 flex-wrap">
              <span class="badge bg-primary">{{ p?.branch }}</span>
              <span class="badge bg-success">CGPA {{ p?.cgpa }}</span>
              <span class="badge bg-info text-dark">Year {{ p?.graduation_year }}</span>
            </div>
          </div>
        </div>
      </div>
      <div class="col-md-8">
        <div class="card shadow-sm">
          <div class="card-body">
            <h6 class="card-title">Edit details</h6>
            <div v-if="loadErr" class="alert alert-danger">{{ loadErr }}</div>
            <LoadingSpinner v-else-if="!p" />
            <template v-else>
              <div class="row g-3">
                <div class="col-md-6">
                  <label class="form-label">Full name</label>
                  <input v-model="edit.full_name" class="form-control" />
                </div>
                <div class="col-md-6">
                  <label class="form-label">Phone</label>
                  <input v-model="edit.phone" class="form-control" />
                </div>
                <div class="col-md-6">
                  <label class="form-label">CGPA</label>
                  <input v-model.number="edit.cgpa" type="number" min="0" max="10" step="0.1" class="form-control" />
                </div>
              </div>
              <button class="btn btn-primary mt-3" type="button" :disabled="saving" @click="save">
                {{ saving ? "Saving…" : "Save" }}
              </button>
            </template>
          </div>
        </div>
        <div class="card shadow-sm mt-3">
          <div class="card-body">
            <h6 class="card-title">Resume</h6>
            <p class="small text-muted mb-2">
              Current file: <strong>{{ p?.resume_path || "None" }}</strong>
            </p>
            <input type="file" class="form-control" accept=".pdf,.doc,.docx" @change="onFile" />
            <button class="btn btn-outline-primary mt-2" type="button" :disabled="!file || uploading" @click="upload">
              {{ uploading ? "Uploading…" : "Upload resume" }}
            </button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed, onMounted, ref } from "vue";
import LoadingSpinner from "../components/LoadingSpinner.vue";
import { getApiBaseUrl } from "../lib/apiBase";
import { apiGet, apiPatch, getToken } from "../lib/api";
import { session } from "../session";
import { useToastStore } from "../stores/toast";
const toast = useToastStore();

const p = ref(null);
const loadErr = ref("");
const edit = ref({ full_name: "", cgpa: 0, phone: "" });
const saving = ref(false);
const file = ref(null);
const uploading = ref(false);

const initials = computed(() => {
  const n = p.value?.full_name || "";
  const parts = n.trim().split(/\s+/);
  if (parts.length >= 2) return (parts[0][0] + parts[1][0]).toUpperCase();
  return n.slice(0, 2).toUpperCase() || "?";
});

async function load() {
  loadErr.value = "";
  try {
    const data = await apiGet("/api/student/profile");
    if (!data.ok) throw new Error(data?.error?.message || "Failed");
    p.value = data.data;
    edit.value = {
      full_name: data.data.full_name,
      cgpa: data.data.cgpa,
      phone: data.data.phone || "",
    };
  } catch (e) {
    loadErr.value = String(e);
  }
}

async function save() {
  saving.value = true;
  try {
    const data = await apiPatch("/api/student/profile", edit.value);
    if (!data.ok) {
      toast.show(data?.error?.message || "Save failed", "danger");
      return;
    }
    toast.show("Profile saved", "success");
    await load();
  } catch (e) {
    toast.show(String(e), "danger");
  } finally {
    saving.value = false;
  }
}

function onFile(e) {
  file.value = e.target.files?.[0] || null;
}

async function upload() {
  if (!file.value) return;
  uploading.value = true;
  try {
    const fd = new FormData();
    fd.append("resume", file.value);
    const token = getToken();
    const base = getApiBaseUrl();
    const res = await fetch(`${base}/api/student/profile/resume`, {
      method: "POST",
      headers: token ? { Authorization: `Bearer ${token}` } : {},
      body: fd,
    });
    const data = await res.json();
    if (!data.ok) {
      toast.show(data?.error?.message || "Upload failed", "danger");
      return;
    }
    toast.show("Resume uploaded", "success");
    await load();
  } catch (e) {
    toast.show(String(e), "danger");
  } finally {
    uploading.value = false;
  }
}

onMounted(load);
</script>
