<script setup>
import { Plus, Search, Pencil, Trash2, ChevronLeft, ChevronRight } from 'lucide-vue-next'
import { formatRupiah, stockBadge } from '../../utils/inventoryHelpers'

defineProps({
  products: Array,
  productMeta: Object,
  loadingProducts: Boolean,
  categories: Array,
  filters: Object,
})

const emit = defineEmits([
  'open-tx-modal',
  'open-create-product',
  'open-edit-product',
  'delete-product',
  'fetch-products',
])
</script>

<template>
  <div class="page-header">
    <div>
      <h1 class="page-title">Inventory</h1>
      <p class="page-subtitle">{{ productMeta.total.toLocaleString('id-ID') }} products in database</p>
    </div>
    <div class="header-meta">
      <button class="btn-secondary" @click="emit('open-tx-modal')">Record Transaction</button>
      <button class="btn-primary" @click="emit('open-create-product')"><Plus :size="15" /> Add Product</button>
    </div>
  </div>

  <section class="panel">
    <div class="toolbar">
      <div class="search-wrap">
        <Search :size="15" class="search-icon" />
        <input v-model="filters.search" class="input with-icon" placeholder="Search product name or SKU..." />
      </div>
      <select v-model="filters.category_id" class="select">
        <option value="">All Categories</option>
        <option v-for="cat in categories" :key="cat.id" :value="cat.id">{{ cat.name }}</option>
      </select>
      <select v-model="filters.status" class="select">
        <option value="all">All Status</option>
        <option value="in_stock">In Stock (≥ 50)</option>
        <option value="low_stock">Low Stock (1–49)</option>
        <option value="out_of_stock">Out of Stock (0)</option>
      </select>
    </div>

    <div v-if="loadingProducts" class="empty-state">Loading products...</div>
    <div v-else-if="!products.length" class="empty-state">No products match your search or filter.</div>
    <div v-else class="table-wrap">
      <table class="data-table">
        <thead>
          <tr>
            <th>Product Name</th>
            <th>SKU</th>
            <th>Category</th>
            <th>Stock</th>
            <th>Price</th>
            <th>Status</th>
            <th style="text-align:right">Actions</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="p in products" :key="p.id">
            <td class="text-strong">{{ p.name }}</td>
            <td><code class="sku-code">{{ p.sku }}</code></td>
            <td class="text-muted">{{ p.category?.name || '-' }}</td>
            <td>{{ p.stock }}</td>
            <td>{{ formatRupiah(p.price) }}</td>
            <td><span class="badge" :class="stockBadge(p.stock).cls">{{ stockBadge(p.stock).label }}</span></td>
            <td>
              <div class="row-actions">
                <button class="icon-btn" @click="emit('open-edit-product', p)" title="Edit"><Pencil :size="14" /></button>
                <button class="icon-btn danger" @click="emit('delete-product', p)" title="Delete"><Trash2 :size="14" /></button>
              </div>
            </td>
          </tr>
        </tbody>
      </table>
    </div>

    <div v-if="productMeta.total_pages > 1" class="pagination-bar">
      <span>Page {{ productMeta.page }} of {{ productMeta.total_pages }}</span>
      <div class="pagination-btns">
        <button class="btn-ghost" :disabled="productMeta.page <= 1" @click="emit('fetch-products', productMeta.page - 1)">
          <ChevronLeft :size="14" /> Prev
        </button>
        <button class="btn-ghost" :disabled="productMeta.page >= productMeta.total_pages" @click="emit('fetch-products', productMeta.page + 1)">
          Next <ChevronRight :size="14" />
        </button>
      </div>
    </div>
  </section>
</template>