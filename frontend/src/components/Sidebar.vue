
<script setup>
defineProps({
  activeMenu: {
    type: String,
    default: 'dashboard'
  }
})

const emit = defineEmits(['navigate'])

const menuItems = [
  { id: 'dashboard', label: 'Dashboard', icon: '▦' },
  { id: 'inventory', label: 'Inventory', icon: '▤' },
  { id: 'categories', label: 'Categories', icon: '▥' }
]

const selectMenu = (menu) => {
  emit('navigate', menu)
}
</script>

<template>
  <aside class="sidebar">
    <div class="sidebar-brand">
      <div class="brand-logo">I</div>

      <div class="brand-info">
        <h2>INVOKU</h2>
        <p>Inventory Management</p>
      </div>
    </div>

    <div class="sidebar-menu">
      <p class="sidebar-label">MAIN MENU</p>

      <button
        v-for="item in menuItems"
        :key="item.id"
        class="menu-item"
        :class="{ active: activeMenu === item.id }"
        @click="selectMenu(item.id)"
      >
        <span class="menu-icon">{{ item.icon }}</span>
        <span>{{ item.label }}</span>
      </button>
    </div>

    <div class="sidebar-bottom">
      <div class="help-section">
        <div class="help-icon">?</div>
        <h3>Need Help?</h3>
        <p>Manage your inventory efficiently with INVOKU.</p>
      </div>

      <div class="stock-threshold">
        <p class="threshold-title">Stock Threshold</p>

        <div class="threshold-item">
          <span class="threshold-dot safe"></span>
          <span>Aman</span>
          <span class="threshold-value">11+ units</span>
        </div>

        <div class="threshold-item">
          <span class="threshold-dot low"></span>
          <span>Menipis</span>
          <span class="threshold-value">1–10 units</span>
        </div>

        <div class="threshold-item">
          <span class="threshold-dot empty"></span>
          <span>Habis</span>
          <span class="threshold-value">0 units</span>
        </div>
      </div>

      <div class="sidebar-footer">
        INVOKU © 2026
      </div>
    </div>
  </aside>
</template>
