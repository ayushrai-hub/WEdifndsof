<template>
  <div class="modal fade" ref="root" tabindex="-1" aria-hidden="true">
    <div class="modal-dialog">
      <div class="modal-content">
        <div class="modal-header">
          <h5 class="modal-title">{{ title }}</h5>
          <button type="button" class="btn-close" data-bs-dismiss="modal" aria-label="Close" />
        </div>
        <div class="modal-body">
          <slot>{{ body }}</slot>
        </div>
        <div class="modal-footer">
          <button type="button" class="btn btn-secondary" data-bs-dismiss="modal" @click="onCancel">Cancel</button>
          <button
            type="button"
            class="btn"
            :class="confirmBtnClass"
            @click="onConfirm"
          >
            {{ confirmLabel }}
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { Modal } from "bootstrap";
import { computed, onBeforeUnmount, onMounted, ref, watch } from "vue";

const props = defineProps({
  title: { type: String, default: "Confirm" },
  body: { type: String, default: "" },
  confirmLabel: { type: String, default: "Confirm" },
  confirmVariant: { type: String, default: "danger" },
  modelValue: { type: Boolean, default: false },
});

const emit = defineEmits(["update:modelValue", "confirm", "cancel"]);

const root = ref(null);
let modal;

const confirmBtnClass = computed(() => {
  const v = props.confirmVariant;
  if (v === "primary") return "btn-primary";
  if (v === "success") return "btn-success";
  if (v === "warning") return "btn-warning";
  return "btn-danger";
});

function onCancel() {
  emit("update:modelValue", false);
  emit("cancel");
}

function onConfirm() {
  emit("confirm");
  modal?.hide();
  emit("update:modelValue", false);
}

onMounted(() => {
  modal = new Modal(root.value);
  root.value.addEventListener("hidden.bs.modal", () => emit("update:modelValue", false));
});

watch(
  () => props.modelValue,
  (v) => {
    if (!modal) return;
    if (v) modal.show();
    else modal.hide();
  }
);

onBeforeUnmount(() => {
  modal?.dispose();
});
</script>
