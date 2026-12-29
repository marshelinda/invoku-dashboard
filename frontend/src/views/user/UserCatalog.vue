<script setup>
import { LayoutGrid, List, Search, ChevronLeft, ChevronRight } from 'lucide-vue-next'
import { stockBadge, getProductVisual } from '../../utils/inventoryHelpers'

defineProps({
  products: Array,
  productMeta: Object,
  loadingProducts: Boolean,
  categories: Array,
  filters: Object,
  viewMode: String,
})

const emit = defineEmits(['update:viewMode', 'fetch-products', 'open-product-detail'])
</script>

<template>
  <div class="page-header">
    <div>
      <h1 class="page-title">Product Catalog</h1>
      <p class="page-subtitle">{{ productMeta.total.toLocaleString('id-ID') }} products available to browse and request</p>
    </div>
    <div class="header-meta">
      <div class="segmented">
        <button :class="{ active: viewMode === 'grid' }" @click="emit('update:viewMode', 'grid')" title="Grid View">
          <LayoutGrid :size="14" style="vertical-align:middle" /> Grid
        </button>
        <button :class="{ active: viewMode === 'table' }" @click="emit('update:viewMode', 'table')" title="Table View">
          <List :size="14" style="vertical-align:middle" /> Table
        </button>
      </div>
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
        <option v-for="c in categories" :key="c.id" :value="c.id">{{ c.name }}</option>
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

    <!-- Grid View -->
    <div v-else-if="viewMode === 'grid'" class="catalog-grid">
      <article
        v-for="p in products"
        :key="p.id"
        class="product-card"
        style="cursor:pointer"
        @click="emit('open-product-detail', p)"
      >
        <div class="product-thumb" :style="{ background: getProductVisual(p).bg }">
          <component :is="getProductVisual(p).icon" :size="32" :style="{ color: getProductVisual(p).accent }" />
          <span>{{ p.sku }}</span>
        </div>
        <div class="product-body">
          <div class="product-top">
            <span class="product-cat">{{ p.category?.name || '-' }}</span>
            <span class="badge" :class="stockBadge(p.stock).cls">{{ stockBadge(p.stock).label }}</span>
          </div>
          <h3 class="product-name">{{ p.name }}</h3>
          <div class="product-footer">
            <span class="text-muted" style="font-size:12px">Available: <strong class="text-strong">{{ p.stock }}</strong></span>
            <button
              class="btn-primary"
              style="padding:6px 12px; font-size:12px"
              :disabled="p.stock === 0"
              @click.stop="emit('open-product-detail', p)"
            >
              {{ p.stock === 0 ? 'Out of Stock' : 'Request' }}
            </button>
          </div>
        </div>
      </article>
    </div>

    <!-- Table View -->
    <div v-else class="table-wrap">
      <table class="data-table">
        <thead>
          <tr>
            <th>Product Name</th>
            <th>SKU</th>
            <th>Category</th>
            <th>Available Stock</th>
            <th>Status</th>
            <th style="text-align:right">Action</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="p in products" :key="p.id" style="cursor:pointer" @click="emit('open-product-detail', p)">
            <td class="text-strong">{{ p.name }}</td>
            <td><code class="sku-code">{{ p.sku }}</code></td>
            <td class="text-muted">{{ p.category?.name || '-' }}</td>
            <td>{{ p.stock }}</td>
            <td><span class="badge" :class="stockBadge(p.stock).cls">{{ stockBadge(p.stock).label }}</span></td>
            <td style="text-align:right">
              <button
                class="btn-secondary"
                style="padding:5px 10px; font-size:12px"
                :disabled="p.stock === 0"
                @click.stop="emit('open-product-detail', p)"
              >
                {{ p.stock === 0 ? 'Unavailable' : 'Request Product' }}
              </button>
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