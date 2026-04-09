<template>
  <div>
    <AppShell
      v-if="shell !== 'none'"
      :variant="shellVariant"
      :show-sidebar="showSidebar"
    >
      <RouterView />
    </AppShell>
    <RouterView v-else />
    <ToastStack />
  </div>
</template>

<script setup>
import { computed } from "vue";
import { useRoute } from "vue-router";
import ToastStack from "./components/ToastStack.vue";
import { AppShell } from "./router";

const route = useRoute();

const shell = computed(() => route.meta.shell ?? "none");

const shellVariant = computed(() => {
  const s = shell.value;
  if (s === "admin" || s === "company" || s === "student") return s;
  return "blank";
});

const showSidebar = computed(() => ["admin", "company", "student"].includes(shell.value));
</script>
