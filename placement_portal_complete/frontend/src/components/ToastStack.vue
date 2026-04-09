<template>
  <div
    class="toast-container position-fixed p-3"
    style="bottom: 1.5rem; right: 1.5rem; z-index: 1100"
  >
    <div
      v-for="t in toast.items"
      :key="t.id"
      class="toast show align-items-center border-0 mb-2"
      :class="toastClass(t.type)"
      role="alert"
    >
      <div class="d-flex">
        <div class="toast-body">{{ t.message }}</div>
        <button
          type="button"
          class="btn-close me-2 m-auto"
          :class="{ 'btn-close-white': t.type === 'success' || t.type === 'danger' || t.type === 'info' }"
          @click="toast.dismiss(t.id)"
        />
      </div>
    </div>
  </div>
</template>

<script setup>
import { useToastStore } from "../stores/toast";

const toast = useToastStore();

function toastClass(type) {
  if (type === "success") return "text-bg-success";
  if (type === "danger") return "text-bg-danger";
  if (type === "warning") return "text-bg-warning";
  return "text-bg-primary";
}
</script>
