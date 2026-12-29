<script setup>
import { Download, Search } from 'lucide-vue-next'
import { formatRupiah, formatDate, stockBadge } from '../../utils/inventoryHelpers'

defineProps({
  summary: Object,
  categories: Array,
  reportType: String,
  reportSearch: String,
  reportCategory: String,
  reportDateFrom: String,
  reportDateTo: String,
  reportProducts: Array,
  reportTransactions: Array,
})

const emit = defineEmits([
  'update:reportType',
  'update:reportSearch',
  'update:reportCategory',
  'update:reportDateFrom',
  'update:reportDateTo',
  'export-csv',
])
</script>

<template>
  <div class="page-header">
    <div>
      <h1 class="page-title">Reports</h1>
      <p class="page-subtitle">Centralized inventory reporting and CSV export from actual database records</p>
    </div>
    <button class="btn-primary" @click="emit('export-csv')">
      <Download :size="15" /> Export CSV
    </button>
  </div>

  <section class="stats-grid">
    <div class="stat-card">
      <span class="stat-label">Total Inventory Value</span>
      <strong class="stat-value lime" style="font-size:20px">{{ formatRupiah(summary.stats.total_asset_value) }}</strong>
    </div>
    <div class="stat-card">
      <span class="stat-label">Total Products</span>
      <strong class="stat-value">{{ summary.stats.total_products }}</strong>
    </div>
    <div class="stat-card">
      <span class="stat-label">Low Stock Items</span>
      <strong class="stat-value">{{ summary.stats.low_stock_count }}</strong>
    </div>
    <div class="stat-card">
      <span class="stat-label">Total Transactions</span>
      <strong class="stat-value cyan">{{ summary.stats.total_transactions }}</strong>
    </div>
  </section>

  <section class="panel">
    <div class="toolbar">
      <div style="display:flex; align-items:center; gap:8px">
        <label style="font-size:12px; color:var(--text-secondary); white-space:nowrap">Report Type</label>
        <select :value="reportType" @change="emit('update:reportType', $event.target.value)" class="select">
          <option value="inventory">Current Inventory Report</option>
          <option value="movement">Stock Movement Report</option>
          <option value="low_stock">Low Stock Report</option>
          <option value="out_of_stock">Out of Stock Report</option>
        </select>
      </div>
      <div class="search-wrap">
        <Search :size="15" class="search-icon" />
        <input
          :value="reportSearch"
          @input="emit('update:reportSearch', $event.target.value)"
          class="input with-icon"
          placeholder="Search product name or SKU..."
        />
      </div>
      <select :value="reportCategory" @change="emit('update:reportCategory', $event.target.value)" class="select">
        <option value="">All Categories</option>
        <option v-for="c in categories" :key="c.id" :value="c.id">{{ c.name }}</option>
      </select>
      <template v-if="reportType === 'movement'">
        <input :value="reportDateFrom" @input="emit('update:reportDateFrom', $event.target.value)" type="date" class="input" />
        <input :value="reportDateTo" @input="emit('update:reportDateTo', $event.target.value)" type="date" class="input" />
      </template>
    </div>

    <div v-if="reportType === 'inventory'">
      <div v-if="reportProducts.length" class="table-wrap">
        <table class="data-table">
          <thead>
            <tr>
              <th>SKU</th>
              <th>Product Name</th>
              <th>Category</th>
              <th>Current Stock</th>
              <th>Price</th>
              <th>Total Stock Value</th>
              <th>Status</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="p in reportProducts" :key="p.id">
              <td><code class="sku-code">{{ p.sku }}</code></td>
              <td class="text-strong">{{ p.name }}</td>
              <td class="text-muted">{{ p.category?.name || '-' }}</td>
              <td>{{ p.stock }}</td>
              <td>{{ formatRupiah(p.price) }}</td>
              <td class="text-strong">{{ formatRupiah(p.stock * p.price) }}</td>
              <td><span class="badge" :class="stockBadge(p.stock).cls">{{ stockBadge(p.stock).label }}</span></td>
            </tr>
          </tbody>
        </table>
      </div>
      <div v-else class="empty-state">No records match the selected report or filters.</div>
    </div>

    <div v-else-if="reportType === 'movement'">
      <div v-if="reportTransactions.length" class="table-wrap">
        <table class="data-table">
          <thead>
            <tr>
              <th>Transaction ID</th>
              <th>Product Name</th>
              <th>Transaction Type</th>
              <th>Quantity</th>
              <th>Date</th>
              <th>Transaction Status</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="tx in reportTransactions" :key="tx.id">
              <td><code class="sku-code">TRX-{{ String(tx.id).padStart(4, '0') }}</code></td>
              <td class="text-strong">{{ tx.product_name }}</td>
              <td><span class="badge" :class="tx.type === 'IN' ? 'success' : 'info'">{{ tx.type === 'IN' ? 'Stock In' : 'Stock Out' }}</span></td>
              <td>{{ tx.quantity }}</td>
              <td class="text-muted">{{ formatDate(tx.created_at) }}</td>
              <td><span class="badge success">Completed</span></td>
            </tr>
          </tbody>
        </table>
      </div>
      <div v-else class="empty-state">No transactions match the selected filters.</div>
    </div>

    <div v-else>
      <div v-if="reportProducts.length" class="table-wrap">
        <table class="data-table">
          <thead>
            <tr>
              <th>SKU</th>
              <th>Product Name</th>
              <th>Category</th>
              <th>Current Stock</th>
              <th>Stock Status</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="p in reportProducts" :key="p.id">
              <td><code class="sku-code">{{ p.sku }}</code></td>
              <td class="text-strong">{{ p.name }}</td>
              <td class="text-muted">{{ p.category?.name || '-' }}</td>
              <td>{{ p.stock }}</td>
              <td><span class="badge" :class="stockBadge(p.stock).cls">{{ stockBadge(p.stock).label }}</span></td>
            </tr>
          </tbody>
        </table>
      </div>
      <div v-else class="empty-state">No products match this report criteria.</div>
    </div>
  </section>
</template>