<template>
  <div class="offcanvas offcanvas-start offcanvas-lg" tabindex="-1" id="ppaSidebar" aria-labelledby="ppaSidebarLabel">
    <div class="offcanvas-header d-lg-none">
      <h5 id="ppaSidebarLabel" class="offcanvas-title">Menu</h5>
      <button type="button" class="btn-close" data-bs-dismiss="offcanvas" aria-label="Close" />
    </div>
    <div class="offcanvas-body p-lg-0">
      <div class="list-group list-group-flush">
        <template v-if="variant === 'admin'">
          <RouterLink
            v-for="l in adminLinks"
            :key="l.to"
            class="list-group-item list-group-item-action d-flex align-items-center gap-2"
            active-class="active"
            :to="l.to"
            data-bs-dismiss="offcanvas"
          >
            <i :class="l.icon" /> {{ l.label }}
          </RouterLink>
        </template>
        <template v-else-if="variant === 'company'">
          <RouterLink
            v-for="l in companyLinks"
            :key="l.to"
            class="list-group-item list-group-item-action d-flex align-items-center gap-2"
            active-class="active"
            :to="l.to"
            data-bs-dismiss="offcanvas"
          >
            <i :class="l.icon" /> {{ l.label }}
          </RouterLink>
        </template>
        <template v-else-if="variant === 'student'">
          <RouterLink
            v-for="l in studentLinks"
            :key="l.to"
            class="list-group-item list-group-item-action d-flex align-items-center gap-2"
            active-class="active"
            :to="l.to"
            data-bs-dismiss="offcanvas"
          >
            <i :class="l.icon" /> {{ l.label }}
          </RouterLink>
        </template>
      </div>
    </div>
  </div>
</template>

<script setup>
defineProps({
  variant: { type: String, default: "guest" },
});

const adminLinks = [
  { to: "/admin/dashboard", label: "Dashboard", icon: "bi bi-speedometer2" },
  { to: "/admin/companies", label: "Companies", icon: "bi bi-building" },
  { to: "/admin/students", label: "Students", icon: "bi bi-people-fill" },
  { to: "/admin/drives", label: "Drives", icon: "bi bi-briefcase-fill" },
  { to: "/admin/applications", label: "Applications", icon: "bi bi-file-earmark-text-fill" },
];

const companyLinks = [
  { to: "/company/dashboard", label: "Dashboard", icon: "bi bi-grid1x2-fill" },
  { to: "/company/drives", label: "My drives", icon: "bi bi-collection" },
  { to: "/company/drives/create", label: "Create drive", icon: "bi bi-plus-circle" },
];

const studentLinks = [
  { to: "/student/dashboard", label: "Dashboard", icon: "bi bi-house-door-fill" },
  { to: "/student/drives", label: "Browse drives", icon: "bi bi-search" },
  { to: "/student/applications", label: "Applications", icon: "bi bi-inboxes-fill" },
  { to: "/student/profile", label: "Profile", icon: "bi bi-person-fill" },
];
</script>
