
<script setup>
import { ref, computed } from 'vue'

const props = defineProps({
  barang: { type: Array, default: () => [] },
  sortedBarang: { type: Array, default: () => [] },
  kategoriList: { type: Array, default: () => [] },
  searchQuery: { type: String, default: '' },
  selectedCategory: { type: String, default: 'Semua Kategori' },
  selectedStatus: { type: String, default: 'Semua Status' },
  sortOrder: { type: String, default: 'asc' },
  loading: { type: Boolean, default: false },
  error: { type: String, default: '' },
  successMessage: { type: String, default: '' }
})

const emit = defineEmits([
  'update:searchQuery',
  'update:selectedCategory',
  'update:selectedStatus',
  'update:sortOrder',
  'add',
  'delete',
  'refresh'
])

const showForm = ref(false)
const showDeleteConfirm = ref(false)
const selectedItem = ref(null)

const formData = ref({
  nama: '',
  kategori: '',
  jumlah_stok: 0,
  lokasi_gudang: ''
})

// Only use categories and locations already present in inventory data.
const availableCategories = computed(() => {
  return [...new Set(props.barang.map(item => item.kategori).filter(Boolean))]
    .sort((a, b) => a.localeCompare(b, 'en'))
})

const availableLocations = computed(() => {
  return [...new Set(props.barang.map(item => item.lokasi_gudang).filter(Boolean))]
    .sort((a, b) => a.localeCompare(b, 'en'))
})

const categoryLabel = (category) => {
  const labels = {
    'Alat Tulis': 'Stationery',
    'Perlengkapan': 'Supplies',
    'Kabel': 'Cables',
    'Aksesori': 'Accessories',
    'Elektronik': 'Electronics',
    'Penyimpanan': 'Storage',
    'Jaringan': 'Networking',
    'Furnitur': 'Furniture'
  }

  return labels[category] || category
}

const locationLabel = (location) => {
  if (!location) return '-'

  return location
    .replace(/^Rak\s+/i, 'Rack ')
    .replace(/^Area\s+/i, 'Area ')
}

const getStockStatus = (stock) => {
  if (stock === 0) return 'Habis'
  if (stock <= 10) return 'Menipis'
  return 'Aman'
}

const stockStatusLabel = (stock) => {
  const status = getStockStatus(stock)

  const labels = {
    Aman: 'In Stock',
    Menipis: 'Low Stock',
    Habis: 'Out of Stock'
  }

  return labels[status]
}

const resetForm = () => {
  formData.value = {
    nama: '',
    kategori: '',
    jumlah_stok: 0,
    lokasi_gudang: ''
  }
}

const openAddForm = () => {
  resetForm()
  showForm.value = true
}

const submitForm = () => {
  if (!formData.value.nama.trim()) return
  if (!formData.value.kategori) return
  if (!formData.value.lokasi_gudang) return
  if (formData.value.jumlah_stok < 0) return

  emit('add', {
    nama: formData.value.nama.trim(),
    kategori: formData.value.kategori,
    jumlah_stok: Number(formData.value.jumlah_stok),
    lokasi_gudang: formData.value.lokasi_gudang
  })

  resetForm()
  showForm.value = false
}

const confirmDelete = (item) => {
  selectedItem.value = item
  showDeleteConfirm.value = true
}

const deleteItem = () => {
  if (!selectedItem.value) return

  emit('delete', selectedItem.value.id)
  showDeleteConfirm.value = false
  selectedItem.value = null
}
</script>

<template>
  <section class="inventory-page">

    <!-- PAGE INTRO -->
    <div class="page-intro">
      <div>
        <h2>Inventory Management</h2>
        <p>Manage, search, and organize all your inventory items.</p>
      </div>

      <button class="primary-button" @click="openAddForm">
        <span>＋</span> Add New Item
      </button>
    </div>

    <!-- SUMMARY -->
    <div class="inventory-summary">
      <div>
        <span>Total Items</span>
        <strong>{{ barang.length }}</strong>
      </div>

      <div>
        <span>Categories</span>
        <strong>{{ availableCategories.length }}</strong>
      </div>

      <div>
        <span>Low / Out of Stock</span>
        <strong>
          {{ barang.filter(item => item.jumlah_stok <= 10).length }}
        </strong>
      </div>
    </div>

    <!-- ALERTS -->
    <div v-if="successMessage" class="alert-message success-message">
      {{ successMessage }}
    </div>

    <div v-if="error" class="alert-message error-message">
      {{ error }}
    </div>

    <!-- INVENTORY TABLE PANEL -->
    <div class="inventory-panel">

      <!-- FILTER TOOLBAR -->
      <div class="inventory-toolbar">

        <div class="search-box">
          <span>⌕</span>
          <input
            :value="searchQuery"
            type="text"
            placeholder="Search item name or category..."
            @input="emit('update:searchQuery', $event.target.value)"
          />
        </div>

        <select
          :value="selectedCategory"
          @change="emit('update:selectedCategory', $event.target.value)"
        >
          <option value="Semua Kategori">All Categories</option>
          <option
            v-for="category in availableCategories"
            :key="category"
            :value="category"
          >
            {{ categoryLabel(category) }}
          </option>
        </select>

        <select
          :value="selectedStatus"
          @change="emit('update:selectedStatus', $event.target.value)"
        >
          <option value="Semua Status">All Stock Status</option>
          <option value="Aman">In Stock</option>
          <option value="Menipis">Low Stock</option>
          <option value="Habis">Out of Stock</option>
        </select>

        <select
          :value="sortOrder"
          @change="emit('update:sortOrder', $event.target.value)"
        >
          <option value="asc">Name: A–Z</option>
          <option value="desc">Name: Z–A</option>
        </select>

      </div>

      <!-- TABLE HEADING -->
      <div class="table-heading">
        <div>
          <h3>All Inventory Items</h3>
          <p>{{ sortedBarang.length }} items found</p>
        </div>

        <button
          class="refresh-button"
          @click="emit('refresh')"
          :disabled="loading"
        >
          ↻ Refresh
        </button>
      </div>

      <!-- LOADING -->
      <div v-if="loading" class="state-message">
        Loading inventory...
      </div>

      <!-- EMPTY -->
      <div v-else-if="sortedBarang.length === 0" class="state-message">
        No inventory items found. Try adjusting your search or filters.
      </div>

      <!-- TABLE -->
      <div v-else class="table-wrapper">
        <table class="inventory-table">
          <thead>
            <tr>
              <th>ID</th>
              <th>Item Name</th>
              <th>Category</th>
              <th>Warehouse Location</th>
              <th>Stock</th>
              <th>Status</th>
              <th>Action</th>
            </tr>
          </thead>

          <tbody>
            <tr v-for="item in sortedBarang" :key="item.id">
              <td>#{{ String(item.id).padStart(3, '0') }}</td>

              <td class="item-name">
                {{ item.nama }}
              </td>

              <td>
                {{ categoryLabel(item.kategori) }}
              </td>

              <td>
                {{ locationLabel(item.lokasi_gudang) }}
              </td>

              <td>
                {{ item.jumlah_stok }} units
              </td>

              <td>
                <span
                  class="stock-badge"
                  :class="{
                    'status-safe': getStockStatus(item.jumlah_stok) === 'Aman',
                    'status-low': getStockStatus(item.jumlah_stok) === 'Menipis',
                    'status-empty': getStockStatus(item.jumlah_stok) === 'Habis'
                  }"
                >
                  {{ stockStatusLabel(item.jumlah_stok) }}
                </span>
              </td>

              <td>
                <button
                  class="delete-button"
                  title="Delete item"
                  @click="confirmDelete(item)"
                >
                  Delete
                </button>
              </td>
            </tr>
          </tbody>
        </table>
      </div>

    </div>

    <!-- ADD ITEM MODAL -->
    <div
      v-if="showForm"
      class="modal-overlay"
      @click.self="showForm = false"
    >
      <div class="modal-card">

        <div class="modal-header">
          <div>
            <h3>Add New Item</h3>
            <p>Enter the inventory item details below.</p>
          </div>

          <button
            class="modal-close"
            type="button"
            @click="showForm = false"
          >
            ×
          </button>
        </div>

        <form @submit.prevent="submitForm">

          <label>
            Item Name
            <input
              v-model.trim="formData.nama"
              type="text"
              placeholder="Enter item name"
              required
            />
          </label>

          <label>
            Category
            <select v-model="formData.kategori" required>
              <option value="" disabled>Select a category</option>
              <option
                v-for="category in availableCategories"
                :key="category"
                :value="category"
              >
                {{ categoryLabel(category) }}
              </option>
            </select>
          </label>

          <label>
            Stock Quantity
            <input
              v-model.number="formData.jumlah_stok"
              type="number"
              min="0"
              step="1"
              required
            />
          </label>

          <label>
            Warehouse Location
            <select v-model="formData.lokasi_gudang" required>
              <option value="" disabled>Select a warehouse location</option>
              <option
                v-for="location in availableLocations"
                :key="location"
                :value="location"
              >
                {{ locationLabel(location) }}
              </option>
            </select>
          </label>

          <div class="modal-actions">
            <button
              type="button"
              class="secondary-button"
              @click="showForm = false"
            >
              Cancel
            </button>

            <button
              type="submit"
              class="primary-button"
              :disabled="availableCategories.length === 0 || availableLocations.length === 0"
            >
              Add Item
            </button>
          </div>

        </form>
      </div>
    </div>

    <!-- DELETE CONFIRMATION -->
    <div
      v-if="showDeleteConfirm"
      class="modal-overlay"
      @click.self="showDeleteConfirm = false"
    >
      <div class="modal-card delete-modal">

        <h3>Delete Inventory Item?</h3>

        <p>
          Are you sure you want to delete
          <strong>{{ selectedItem?.nama }}</strong>?
          This action cannot be undone.
        </p>

        <div class="modal-actions">
          <button
            class="secondary-button"
            @click="showDeleteConfirm = false"
          >
            Cancel
          </button>

          <button class="danger-button" @click="deleteItem">
            Yes, Delete
          </button>
        </div>

      </div>
    </div>

  </section>
</template>
