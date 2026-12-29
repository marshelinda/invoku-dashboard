<script setup>
import { ref, watch, nextTick, onMounted } from 'vue'
import Chart from 'chart.js/auto'
import { Package, Clock, CheckCircle2, Boxes } from 'lucide-vue-next'
import { formatDate, stockBadge, reqBadge, getProductVisual } from '../../utils/inventoryHelpers'

const props = defineProps({
  theme: String,
  user: Object,
  todayLabel: String,
  summary: Object,
  userStats: Object,
  myRequests: Array,
  allProducts: Array,
})

const emit = defineEmits([
  'go-page',
  'open-requests-filter',
  'open-request-detail',
  'open-product-detail',
])

const userRequestCanvas = ref(null)
let userRequestChart = null

function renderChart() {
  nextTick(() => {
    const totalReqs = props.myRequests?.length || 0
    if (userRequestCanvas.value && totalReqs > 0) {
      if (userRequestChart) userRequestChart.destroy()
      userRequestChart = new Chart(userRequestCanvas.value, {
        type: 'doughnut',
        data: {
          labels: ['Pending', 'Approved', 'Rejected', 'Completed'],
          datasets: [
            {
              data: [
                props.userStats.pending,
                props.userStats.approved,
                props.userStats.rejected,
                props.userStats.completed,
              ],
              backgroundColor: ['#FFBD59', '#00D9FF', '#FF657A', '#B7FF35'],
              borderColor: props.theme === 'dark' ? '#11151B' : '#FFFFFF',
              borderWidth: 2,
            },
          ],
        },
        options: {
          responsive: true,
          maintainAspectRatio: false,
          cutout: '68%',
          plugins: { legend: { display: false } },
        },
      })
    }
  })
}

watch(
  () => [props.theme, props.myRequests, props.userStats],
  () => renderChart(),
  { deep: true }
)

onMounted(() => renderChart())
</script>

<template>
  <div class="page-header">
    <div>
      <h1 class="page-title">Welcome back, {{ user.username }}</h1>
      <p class="page-subtitle">Overview of available products and your inventory requests.</p>
    </div>
    <div class="header-meta">
      <span class="date-pill">{{ todayLabel }}</span>
      <button class="btn-primary" @click="emit('go-page', 'catalog')"><Package :size="15" /> Browse Catalog</button>
    </div>
  </div>

  <section class="stats-grid">
    <div class="stat-card" style="cursor:pointer" @click="emit('go-page', 'catalog')">
      <div class="stat-head"><span class="stat-label">Available Products</span><div class="stat-icon"><Package :size="16" /></div></div>
      <strong class="stat-value lime">{{ summary.stats.total_products.toLocaleString('id-ID') }}</strong>
      <span class="stat-desc">Browse Catalog →</span>
    </div>
    <div class="stat-card" style="cursor:pointer" @click="emit('open-requests-filter', 'Pending')">
      <div class="stat-head"><span class="stat-label">Pending Requests</span><div class="stat-icon warn"><Clock :size="16" /></div></div>
      <strong class="stat-value">{{ userStats.pending }}</strong>
      <span class="stat-desc">Waiting approval →</span>
    </div>
    <div class="stat-card" style="cursor:pointer" @click="emit('open-requests-filter', 'Approved')">
      <div class="stat-head"><span class="stat-label">Approved Requests</span><div class="stat-icon cyan"><CheckCircle2 :size="16" /></div></div>
      <strong class="stat-value cyan">{{ userStats.approved }}</strong>
      <span class="stat-desc">Approved by Admin →</span>
    </div>
    <div class="stat-card" style="cursor:pointer" @click="emit('open-requests-filter', 'Completed')">
      <div class="stat-head"><span class="stat-label">Completed Requests</span><div class="stat-icon"><Boxes :size="16" /></div></div>
      <strong class="stat-value">{{ userStats.completed }}</strong>
      <span class="stat-desc">Fulfilled items →</span>
    </div>
  </section>

  <section class="grid-2-1">
    <div class="panel">
      <div class="panel-header">
        <div>
          <h2 class="panel-title">My Recent Requests</h2>
          <p class="panel-sub">Latest product requests submitted by your account</p>
        </div>
        <button class="link-btn" @click="emit('go-page', 'requests')">View All</button>
      </div>
      <div v-if="myRequests.length" class="table-wrap">
        <table class="data-table">
          <thead>
            <tr>
              <th>Request ID</th>
              <th>Product Name</th>
              <th>Qty</th>
              <th>Date</th>
              <th>Status</th>
            </tr>
          </thead>
          <tbody>
            <tr
              v-for="r in myRequests.slice(0, 5)"
              :key="r.id"
              style="cursor:pointer"
              @click="emit('open-request-detail', r)"
            >
              <td><code class="sku-code">{{ r.id }}</code></td>
              <td class="text-strong">{{ r.product_name }}</td>
              <td>{{ r.quantity }}</td>
              <td class="text-muted">{{ formatDate(r.date) }}</td>
              <td><span class="badge" :class="reqBadge(r.status)">{{ r.status }}</span></td>
            </tr>
          </tbody>
        </table>
      </div>
      <div v-else class="empty-state">
        You haven't submitted any product requests yet. Browse the catalog to request an item.
      </div>
    </div>

    <div class="panel">
      <div class="panel-header">
        <div>
          <h2 class="panel-title">Request Status Overview</h2>
          <p class="panel-sub">Your request breakdown</p>
        </div>
      </div>
      <div v-if="myRequests.length" class="donut-layout">
        <div class="donut-box"><canvas ref="userRequestCanvas"></canvas></div>
        <div class="legend-list">
          <div class="legend-row" style="cursor:pointer" @click="emit('open-requests-filter', 'Pending')">
            <span class="legend-left"><span class="legend-dot" style="background:#FFBD59"></span>Pending</span>
            <span class="legend-val">{{ userStats.pending }}</span>
          </div>
          <div class="legend-row" style="cursor:pointer" @click="emit('open-requests-filter', 'Approved')">
            <span class="legend-left"><span class="legend-dot" style="background:#00D9FF"></span>Approved</span>
            <span class="legend-val">{{ userStats.approved }}</span>
          </div>
          <div class="legend-row" style="cursor:pointer" @click="emit('open-requests-filter', 'Rejected')">
            <span class="legend-left"><span class="legend-dot" style="background:#FF657A"></span>Rejected</span>
            <span class="legend-val">{{ userStats.rejected }}</span>
          </div>
          <div class="legend-row" style="cursor:pointer" @click="emit('open-requests-filter', 'Completed')">
            <span class="legend-left"><span class="legend-dot" style="background:#B7FF35"></span>Completed</span>
            <span class="legend-val">{{ userStats.completed }}</span>
          </div>
        </div>
      </div>
      <div v-else class="chart-empty">
        <strong>No request data yet</strong>
        <span>Status breakdown will appear once you submit a request.</span>
      </div>
    </div>
  </section>

  <section class="panel">
    <div class="panel-header">
      <div>
        <h2 class="panel-title">Available Products Overview</h2>
        <p class="panel-sub">Preview of products currently available in the catalog</p>
      </div>
      <button class="link-btn" @click="emit('go-page', 'catalog')">View All</button>
    </div>
    <div v-if="allProducts.filter((p) => p.stock > 0).length" class="catalog-grid">
      <article
        v-for="p in allProducts.filter((p) => p.stock > 0).slice(0, 8)"
        :key="p.id"
        class="product-card"
        style="cursor:pointer"
        @click="emit('open-product-detail', p)"
      >
        <div class="product-thumb" :style="{ background: getProductVisual(p).bg }">
          <component :is="getProductVisual(p).icon" :size="30" :style="{ color: getProductVisual(p).accent }" />
          <span>{{ p.sku }}</span>
        </div>
        <div class="product-body">
          <div class="product-top">
            <span class="product-cat">{{ p.category?.name || '-' }}</span>
            <span class="badge" :class="stockBadge(p.stock).cls">{{ stockBadge(p.stock).label }}</span>
          </div>
          <h3 class="product-name">{{ p.name }}</h3>
          <div class="product-footer">
            <span class="text-muted" style="font-size:12px">Stock: <strong class="text-strong">{{ p.stock }}</strong></span>
            <button class="btn-secondary" style="padding:5px 10px; font-size:12px" @click.stop="emit('open-product-detail', p)">
              Request
            </button>
          </div>
        </div>
      </article>
    </div>
    <div v-else class="empty-state">No available products found in the catalog.</div>
  </section>
</template>