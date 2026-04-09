<template>
  <div class="min-vh-100 d-flex flex-column bg-light">
    <NavbarComponent v-if="variant !== 'guest' && variant !== 'blank'" :variant="variant" />
    <div class="flex-grow-1 d-flex flex-column flex-lg-row overflow-hidden">
      <SidebarComponent
        v-if="showSidebar"
        class="border-end bg-white"
        style="min-width: 220px"
        :variant="variant"
      />
      <main class="flex-grow-1 overflow-auto p-4">
        <slot />
      </main>
    </div>
  </div>
</template>

<script setup>
import NavbarComponent from "./NavbarComponent.vue";
import SidebarComponent from "./SidebarComponent.vue";

defineProps({
  variant: { type: String, default: "blank" },
  showSidebar: { type: Boolean, default: true },
});
</script>
