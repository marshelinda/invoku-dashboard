
<script setup>
import { ref, computed, onMounted } from 'vue'
import { useInventory } from './composables/useInventory'

import Sidebar from './components/Sidebar.vue'
import Topbar from './components/Topbar.vue'
import DashboardView from './views/DashboardView.vue'
import InventoryView from './views/InventoryView.vue'
import CategoriesView from './views/CategoriesView.vue'

const activeMenu = ref('dashboard')

const {
  barang,
  loading,
  error,
  successMessage,
  searchQuery,
  selectedCategory,
  selectedStatus,
  sortOrder,
  fetchBarang,
  totalBarang,
  stokMenipisHabis,
  jumlahKategori,
  totalUnit,
  kategoriList,
  categorySummary,
  locationSummary,
  stockSummary,
  filteredBarang,
  sortedBarang,
  restockItems,
  addBarang,
  deleteBarang,
  getStockStatus
} = useInventory()

const pageTitle = computed(() => {
  const titles = {
    dashboard: 'Dashboard',
    inventory: 'Inventory',
    categories: 'Categories'
  }
  return titles[activeMenu.value]
})

const pageSubtitle = computed(() => {
  const subtitles = {
    dashboard: 'Monitor and manage your inventory in one place.',
    inventory: 'Manage, search, and organize all your inventory items.',
    categories: 'View inventory distribution across categories.'
  }
  return subtitles[activeMenu.value]
})

onMounted(() => {
  fetchBarang()
})
</script>

<template>
  <div class="app-layout">
    <Sidebar
      :active-menu="activeMenu"
      @navigate="activeMenu = $event"
    />

    <main class="main-content">
      <Topbar
        :title="pageTitle"
        :subtitle="pageSubtitle"
      />

      <div class="page-content">
        <DashboardView
          v-if="activeMenu === 'dashboard'"
          :barang="barang"
          :total-barang="totalBarang"
          :stok-menipis-habis="stokMenipisHabis"
          :jumlah-kategori="jumlahKategori"
          :total-unit="totalUnit"
          :loading="loading"
          :error="error"
        />

        <InventoryView
          v-else-if="activeMenu === 'inventory'"
          :barang="barang"
          :sorted-barang="sortedBarang"
          :kategori-list="kategoriList"
          :search-query="searchQuery"
          :selected-category="selectedCategory"
          :selected-status="selectedStatus"
          :sort-order="sortOrder"
          :loading="loading"
          :error="error"
          :success-message="successMessage"
          @update:search-query="searchQuery = $event"
          @update:selected-category="selectedCategory = $event"
          @update:selected-status="selectedStatus = $event"
          @update:sort-order="sortOrder = $event"
          @add="addBarang"
          @delete="deleteBarang"
          @refresh="fetchBarang"
        />

        <CategoriesView
          v-else-if="activeMenu === 'categories'"
          :category-summary="categorySummary"
          :loading="loading"
          :error="error"
        />
      </div>
    </main>
  </div>
</template>
