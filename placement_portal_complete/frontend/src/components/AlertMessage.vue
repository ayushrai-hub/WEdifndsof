<template>
  <div
    v-if="show"
    class="alert alert-dismissible fade show"
    :class="alertClass"
    role="alert"
  >
    {{ message }}
    <button type="button" class="btn-close" aria-label="Close" @click="onDismiss" />
  </div>
</template>

<script setup>
import { computed, onMounted, onUnmounted, watch } from "vue";

const props = defineProps({
  type: { type: String, default: "info" },
  message: { type: String, default: "" },
  show: { type: Boolean, default: false },
  autoMs: { type: Number, default: 4000 },
});

const emit = defineEmits(["dismissed"]);

const alertClass = computed(() => {
  const t = props.type;
  if (t === "success") return "alert-success";
  if (t === "danger") return "alert-danger";
  if (t === "warning") return "alert-warning";
  return "alert-info";
});

let timer;
function onDismiss() {
  emit("dismissed");
}

watch(
  () => props.show,
  (v) => {
    clearTimeout(timer);
    if (v && props.autoMs > 0) {
      timer = setTimeout(() => emit("dismissed"), props.autoMs);
    }
  }
);

onMounted(() => {
  if (props.show && props.autoMs > 0) {
    timer = setTimeout(() => emit("dismissed"), props.autoMs);
  }
});

onUnmounted(() => clearTimeout(timer));
</script>
