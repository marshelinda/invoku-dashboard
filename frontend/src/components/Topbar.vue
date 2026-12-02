
<script setup>
defineProps({
  title: {
    type: String,
    default: 'Dashboard'
  },
  subtitle: {
    type: String,
    default: 'Monitor and manage your inventory in one place.'
  }
})
</script>

<template>
  <header class="topbar">
    <div class="topbar-heading">
      <div class="breadcrumb">
        <span>Workspace</span>
        <span class="breadcrumb-separator">/</span>
        <strong>{{ title }}</strong>
      </div>

      <div class="mobile-page-title">
        <h2>{{ title }}</h2>
        <p>{{ subtitle }}</p>
      </div>
    </div>

    <div class="topbar-profile">
      <div class="profile-avatar">A</div>

      <div class="profile-info">
        <strong>Administrator</strong>
        <span>Inventory Manager</span>
      </div>
    </div>
  </header>
</template>
