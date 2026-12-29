<script setup>
import { ref, watch, nextTick, onMounted } from 'vue'
import Chart from 'chart.js/auto'
import {
  Package,
  Boxes,
  AlertTriangle,
  PackageX,
  Clock,
  Plus,
  ArrowDownLeft,
  ArrowUpRight,
} from 'lucide-vue-next'
import { formatDate, stockBadge, reqBadge } from '../../utils/inventoryHelpers'

const props = defineProps({
  theme: String,
  todayLabel: String,
  summary: Object,
  outOfStockCount: Number,
  adminRequestStats: Object,
  movementRange: String,
  movementData: Object,
  categoryStats: Array,
  donutColors: Array,
  dashboardStatusFilter: String,
  dashboardStatusItems: Array,
  userRequests: Array,
})

const emit = defineEmits([
  'update:movementRange',
  'update:dashboardStatusFilter',
  'go-page',
  'open-create-product',
  'open-inventory-status',
  'open-inventory-category',
  'open-admin-requests-pending',
  'open-admin-request-detail',
])

const movementCanvas = ref(null)
const categoryCanvas = ref(null)
let movementChart = null
let categoryChart = null

function renderCharts() {
  const textColor = props.theme === 'dark' ? '#89939E' : '#718078'
  const gridColor = props.theme === 'dark' ? '#1F262F' : '#E6ECE7'
  const lime = props.theme === 'dark' ? '#B7FF35' : '#648D45'
  const cyan = props.theme === 'dark' ? '#00D9FF' : '#268A9C'

  nextTick(() => {
    if (movementCanvas.value && props.movementData?.hasData) {
      if (movementChart) movementChart.destroy()
      movementChart = new Chart(movementCanvas.value, {
        type: 'line',
        data: {
          labels: props.movementData.labels,
          datasets: [
            {
              label: 'Stock In',
              data: props.movementData.inData,
              borderColor: lime,
              backgroundColor: props.theme === 'dark' ? 'rgba(183,255,53,0.12)' : 'rgba(100,141,69,0.14)',
              borderWidth: 2,
              tension: 0.3,
              fill: true,
            },
            {
              label: 'Stock Out',
              data: props.movementData.outData,
              borderColor: cyan,
              backgroundColor: props.theme === 'dark' ? 'rgba(0,217,255,0.10)' : 'rgba(38,138,156,0.12)',
              borderWidth: 2,
              tension: 0.3,
              fill: true,
            },
          ],
        },
        options: {
          responsive: true,
          maintainAspectRatio: false,
          interaction: { mode: 'index', intersect: false },
          plugins: { legend: { labels: { color: textColor, boxWidth: 10 } } },
          scales: {
            x: { ticks: { color: textColor }, grid: { color: gridColor } },
            y: { beginAtZero: true, ticks: { color: textColor }, grid: { color: gridColor } },
          },
        },
      })
    }

    if (categoryCanvas.value && props.categoryStats?.length > 0) {
      if (categoryChart) categoryChart.destroy()
      categoryChart = new Chart(categoryCanvas.value, {
        type: 'doughnut',
        data: {
          labels: props.categoryStats.map((c) => c.name),
          datasets: [
            {
              data: props.categoryStats.map((c) => c.product_count),
              backgroundColor: props.donutColors,
              borderColor: props.theme === 'dark' ? '#11151B' : '#FFFFFF',
              borderWidth: 2,
            },
          ],
        },
        options: {
          responsive: true,
          maintainAspectRatio: false,
          cutout: '66%',
          plugins: { legend: { display: false } },
        },
      })
    }
  })
}

watch(
  () => [props.theme, props.movementData, props.categoryStats],
  () => renderCharts(),
  { deep: true }
)

onMounted(() => renderCharts())
</script>

<template>
  <div class="page-header">
    <div>
      <h1 class="page-title">Welcome back, Admin</h1>
      <p class="page-subtitle">Overview of actual inventory records, categories, and stock movements.</p>
    </div>
    <div class="header-meta">
      <span class="date-pill">{{ todayLabel }}</span>
      <button class="btn-primary" @click="emit('open-create-product')"><Plus :size="15" /> Add Product</button>
    </div>
  </div>

  <!-- 5 Summary Cards -->
  <section class="stats-grid" style="grid-template-columns: repeat(auto-fit, minmax(175px, 1fr))">
    <div class="stat-card" style="cursor:pointer" @click="emit('go-page', 'inventory')">
      <div class="stat-head"><span class="stat-label">Total Products</span><div class="stat-icon"><Package :size="16" /></div></div>
      <strong class="stat-value lime">{{ summary.stats.total_products.toLocaleString('id-ID') }}</strong>
      <span class="stat-desc">View Inventory →</span>
    </div>
    <div class="stat-card" style="cursor:pointer" @click="emit('go-page', 'inventory')">
      <div class="stat-head"><span class="stat-label">Total Stock</span><div class="stat-icon cyan"><Boxes :size="16" /></div></div>
      <strong class="stat-value cyan">{{ summary.stats.total_stock.toLocaleString('id-ID') }}</strong>
      <span class="stat-desc">Units in database</span>
    </div>
    <div class="stat-card" style="cursor:pointer" @click="emit('open-inventory-status', 'low_stock')">
      <div class="stat-head"><span class="stat-label">Low Stock</span><div class="stat-icon warn"><AlertTriangle :size="16" /></div></div>
      <strong class="stat-value">{{ summary.stats.low_stock_count }}</strong>
      <span class="stat-desc">Stock 1–49 →</span>
    </div>
    <div class="stat-card" style="cursor:pointer" @click="emit('open-inventory-status', 'out_of_stock')">
      <div class="stat-head"><span class="stat-label">Out of Stock</span><div class="stat-icon danger"><PackageX :size="16" /></div></div>
      <strong class="stat-value">{{ outOfStockCount }}</strong>
      <span class="stat-desc">Stock = 0 →</span>
    </div>
    <div class="stat-card" style="cursor:pointer" @click="emit('open-admin-requests-pending')">
      <div class="stat-head"><span class="stat-label">Pending Requests</span><div class="stat-icon warn"><Clock :size="16" /></div></div>
      <strong class="stat-value" :class="{ lime: adminRequestStats.pending > 0 }">
        {{ adminRequestStats.pending }}
      </strong>
      <span class="stat-desc">
        {{ adminRequestStats.pending > 0 ? 'Need approval →' : 'All caught up' }}
      </span>
    </div>
  </section>

  <section class="grid-2-1">
    <div class="panel">
      <div class="panel-header">
        <div>
          <h2 class="panel-title">Stock Movement</h2>
          <p class="panel-sub">Actual Stock In & Stock Out from database transactions</p>
        </div>
        <div class="segmented">
          <button :class="{ active: movementRange === 'daily' }" @click="emit('update:movementRange', 'daily')">Daily</button>
          <button :class="{ active: movementRange === 'weekly' }" @click="emit('update:movementRange', 'weekly')">Weekly</button>
          <button :class="{ active: movementRange === 'monthly' }" @click="emit('update:movementRange', 'monthly')">Monthly</button>
        </div>
      </div>
      <div v-if="movementData.hasData" class="chart-box"><canvas ref="movementCanvas"></canvas></div>
      <div v-else class="chart-empty">
        <strong>No transactions recorded for this period</strong>
        <span>Save a Stock In or Stock Out transaction to see live movement data.</span>
      </div>
    </div>

    <div class="panel">
      <div class="panel-header">
        <div>
          <h2 class="panel-title">Inventory by Category</h2>
          <p class="panel-sub">Actual database distribution</p>
        </div>
        <button class="link-btn" @click="emit('go-page', 'categories')">View All</button>
      </div>
      <div v-if="categoryStats.length" class="donut-layout">
        <div class="donut-box"><canvas ref="categoryCanvas"></canvas></div>
        <div class="legend-list scrollable">
          <div
            v-for="(c, i) in categoryStats"
            :key="c.id"
            class="legend-row"
            style="cursor:pointer"
            @click="emit('open-inventory-category', c.id)"
          >
            <span class="legend-left">
              <span class="legend-dot" :style="{ background: donutColors[i % donutColors.length] }"></span>
              {{ c.name }}
            </span>
            <span class="legend-val">{{ c.product_count }} ({{ c.percentage }}%)</span>
          </div>
        </div>
      </div>
      <div v-else class="chart-empty"><span>No categories found.</span></div>
    </div>
  </section>

  <!-- Stock Status Overview -->
  <section class="panel">
    <div class="panel-header">
      <div style="display:flex; align-items:center; gap:12px; flex-wrap:wrap">
        <h2 class="panel-title">Stock Status Overview</h2>
        <div class="segmented">
          <button :class="{ active: dashboardStatusFilter === 'in_stock' }" @click="emit('update:dashboardStatusFilter', 'in_stock')">In Stock</button>
          <button :class="{ active: dashboardStatusFilter === 'low_stock' }" @click="emit('update:dashboardStatusFilter', 'low_stock')">Low Stock</button>
          <button :class="{ active: dashboardStatusFilter === 'out_of_stock' }" @click="emit('update:dashboardStatusFilter', 'out_of_stock')">Out of Stock</button>
        </div>
      </div>
      <button class="link-btn" @click="emit('open-inventory-status', dashboardStatusFilter)">View All</button>
    </div>
    <div v-if="dashboardStatusItems.length" class="table-wrap">
      <table class="data-table">
        <thead><tr><th>Product Name</th><th>SKU</th><th>Category</th><th>Current Stock</th><th>Status</th></tr></thead>
        <tbody>
          <tr v-for="item in dashboardStatusItems" :key="item.id">
            <td class="text-strong">{{ item.name }}</td>
            <td><code class="sku-code">{{ item.sku }}</code></td>
            <td class="text-muted">{{ item.category?.name || '-' }}</td>
            <td>{{ item.stock }} {{ item.unit }}</td>
            <td><span class="badge" :class="stockBadge(item.stock).cls">{{ stockBadge(item.stock).label }}</span></td>
          </tr>
        </tbody>
      </table>
    </div>
    <div v-else class="empty-state">No products match the selected stock status.</div>
  </section>

  <!-- Recent Transactions -->
  <section class="panel">
    <div class="panel-header">
      <div>
        <h2 class="panel-title">Recent Transactions</h2>
        <p class="panel-sub">Latest recorded stock movements</p>
      </div>
      <button class="link-btn" @click="emit('go-page', 'stock')">View All</button>
    </div>
    <div v-if="summary.recent_transactions.length" class="table-wrap">
      <table class="data-table">
        <thead><tr><th>Transaction ID</th><th>Product</th><th>Type</th><th>Quantity</th><th>Date</th><th>Status</th></tr></thead>
        <tbody>
          <tr v-for="tx in summary.recent_transactions.slice(0, 6)" :key="tx.id">
            <td><code class="sku-code">TRX-{{ String(tx.id).padStart(4, '0') }}</code></td>
            <td class="text-strong">{{ tx.product_name }}</td>
            <td>
              <span class="badge" :class="tx.type === 'IN' ? 'success' : 'info'">
                <ArrowDownLeft v-if="tx.type === 'IN'" :size="11" />
                <ArrowUpRight v-else :size="11" />
                {{ tx.type === 'IN' ? 'Stock In' : 'Stock Out' }}
              </span>
            </td>
            <td>{{ tx.quantity }}</td>
            <td class="text-muted">{{ formatDate(tx.created_at) }}</td>
            <td><span class="badge success">Completed</span></td>
          </tr>
        </tbody>
      </table>
    </div>
    <div v-else class="empty-state">No recent transactions yet.</div>
  </section>

  <!-- Incoming Requests Preview -->
  <section class="panel">
    <div class="panel-header">
      <div>
        <h2 class="panel-title">Incoming Requests</h2>
        <p class="panel-sub">Latest product requests waiting for review</p>
      </div>
      <button class="link-btn" @click="emit('go-page', 'requests')">View All</button>
    </div>
    <div v-if="userRequests.length" class="table-wrap">
      <table class="data-table">
        <thead>
          <tr>
            <th>Request ID</th>
            <th>Requester</th>
            <th>Product</th>
            <th>Qty</th>
            <th>Date</th>
            <th>Status</th>
          </tr>
        </thead>
        <tbody>
          <tr
            v-for="r in userRequests.slice(0, 5)"
            :key="r.id"
            style="cursor:pointer"
            @click="emit('open-admin-request-detail', r)"
          >
            <td><code class="sku-code">{{ r.id }}</code></td>
            <td class="text-strong">{{ r.user }}</td>
            <td>{{ r.product_name }}</td>
            <td>{{ r.quantity }}</td>
            <td class="text-muted">{{ formatDate(r.date) }}</td>
            <td><span class="badge" :class="reqBadge(r.status)">{{ r.status }}</span></td>
          </tr>
        </tbody>
      </table>
    </div>
    <div v-else class="empty-state">No incoming requests yet.</div>
  </section>
</template>