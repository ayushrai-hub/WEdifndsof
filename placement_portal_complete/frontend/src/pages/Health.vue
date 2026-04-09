<template>
  <div class="card">
    <div class="card-body">
      <h5 class="card-title">API Health</h5>
      <p class="mb-0"><strong>Status:</strong> {{ status }}</p>
      <p class="mb-0 text-muted" v-if="raw"><small>{{ raw }}</small></p>
    </div>
  </div>
</template>

<script setup>
import { onMounted, ref } from "vue";
import { apiGet } from "../lib/api";

const status = ref("loading...");
const raw = ref("");

onMounted(async () => {
  try {
    const data = await apiGet("/api/health");
    raw.value = JSON.stringify(data);
    status.value = data?.data?.status || "unknown";
  } catch (e) {
    status.value = "error";
    raw.value = String(e);
  }
});
</script>

