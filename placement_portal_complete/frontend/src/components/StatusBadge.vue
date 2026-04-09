<template>
  <span class="badge" :class="badgeClass">{{ label }}</span>
</template>

<script setup>
import { computed } from "vue";

const props = defineProps({
  status: { type: String, default: "" },
  studentLabelForPending: { type: Boolean, default: false },
});

const label = computed(() => {
  if (props.studentLabelForPending && props.status === "pending") return "Applied";
  return props.status || "—";
});

const badgeClass = computed(() => {
  const s = props.status || "";
  const map = {
    pending: "bg-warning text-dark",
    shortlisted: "bg-primary",
    selected: "bg-success",
    rejected: "bg-danger",
    approved: "bg-success",
    active: "bg-success",
    disabled: "bg-secondary",
    inactive: "bg-secondary",
    closed: "bg-secondary",
    blacklisted: "bg-dark",
  };
  if (s === "pending" && props.studentLabelForPending) return "bg-info text-dark";
  return map[s] || "bg-secondary";
});
</script>
