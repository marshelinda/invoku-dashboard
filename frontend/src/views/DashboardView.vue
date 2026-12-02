
<script setup>
import { computed } from 'vue'

const props = defineProps({
  barang: { type: Array, default: () => [] },
  totalBarang: { type: Number, default: 0 },
  stokMenipisHabis: { type: Number, default: 0 },
  jumlahKategori: { type: Number, default: 0 },
  totalUnit: { type: Number, default: 0 },
  loading: { type: Boolean, default: false },
  error: { type: String, default: '' }
})

// CATEGORY TRANSLATION
function categoryLabel(category) {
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

// NUMBER FORMAT
function formatNumber(value) {
  return Number(value || 0).toLocaleString('en-US')
}

// STOCK STATUS
function stockStatus(stock) {
  if (stock === 0) return 'Out of Stock'
  if (stock <= 10) return 'Low Stock'
  return 'In Stock'
}

// 1. STOCK COMPOSITION BY CATEGORY
const categoryColors = [
  '#B9382F',
  '#E87932',
  '#F3B27F',
  '#D9A08B',
  '#8C756B',
  '#6F8D7B',
  '#B8A18D',
  '#C9C1BA'
]

const categorySummary = computed(() => {
  const summary = props.barang.reduce((result, item) => {
    const category = item.kategori || 'Other'

    if (!result[category]) {
      result[category] = {
        nama: category,
        totalUnit: 0
      }
    }

    result[category].totalUnit += item.jumlah_stok

    return result
  }, {})

  return Object.values(summary).sort(
    (a, b) => b.totalUnit - a.totalUnit
  )
})

const categoryDonutStyle = computed(() => {
  const total = props.totalUnit || 1
  let current = 0

  const segments = categorySummary.value.map((item, index) => {
    const start = current
    current += (item.totalUnit / total) * 100

    return `${categoryColors[index % categoryColors.length]} ${start}% ${current}%`
  })

  return {
    background: `conic-gradient(${segments.join(', ')})`
  }
})

// 2. STOCK CONDITION BY WAREHOUSE AREA
const locationSummary = computed(() => {
  const summary = props.barang.reduce((result, item) => {
    const location = item.lokasi_gudang || 'Other'
    const match = location.match(/^(Rak|Area)\s+([A-Z])/i)

    const groupName = match
      ? `${match[1].toLowerCase() === 'rak' ? 'Rack' : 'Area'} ${match[2].toUpperCase()}`
      : 'Other'

    if (!result[groupName]) {
      result[groupName] = {
        nama: groupName,
        aman: 0,
        menipis: 0,
        habis: 0,
        total: 0
      }
    }

    const group = result[groupName]
    group.total += 1

    if (item.jumlah_stok === 0) {
      group.habis += 1
    } else if (item.jumlah_stok <= 10) {
      group.menipis += 1
    } else {
      group.aman += 1
    }

    return result
  }, {})

  return Object.values(summary).sort((a, b) =>
    a.nama.localeCompare(b.nama, 'en')
  )
})

// 3. STOCK QUANTITY DISTRIBUTION
const stockBuckets = computed(() => {
  const buckets = [
    { label: '0', min: 0, max: 0, jumlah: 0 },
    { label: '1–5', min: 1, max: 5, jumlah: 0 },
    { label: '6–10', min: 6, max: 10, jumlah: 0 },
    { label: '11–20', min: 11, max: 20, jumlah: 0 },
    { label: '21–30', min: 21, max: 30, jumlah: 0 },
    { label: '>30', min: 31, max: Infinity, jumlah: 0 }
  ]

  props.barang.forEach(item => {
    const bucket = buckets.find(
      range =>
        item.jumlah_stok >= range.min &&
        item.jumlah_stok <= range.max
    )

    if (bucket) bucket.jumlah += 1
  })

  return buckets
})

const maxBucket = computed(() =>
  Math.max(...stockBuckets.value.map(item => item.jumlah), 1)
)

// 4. TOP 5 ITEMS BY STOCK VOLUME
const topStockItems = computed(() =>
  [...props.barang]
    .sort((a, b) => b.jumlah_stok - a.jumlah_stok)
    .slice(0, 5)
)

const maxTopStock = computed(() =>
  Math.max(...topStockItems.value.map(item => item.jumlah_stok), 1)
)

// 5. RESTOCK PRIORITY
const restockItems = computed(() =>
  props.barang
    .filter(item => item.jumlah_stok <= 10)
    .sort((a, b) => {
      if (a.jumlah_stok !== b.jumlah_stok) {
        return a.jumlah_stok - b.jumlah_stok
      }

      return a.nama.localeCompare(b.nama, 'en')
    })
)
</script>

<template>
  <div class="dashboard-view">

    <!-- PAGE INTRODUCTION -->
    <section class="page-heading">
      <div>
        <span class="eyebrow">OVERVIEW</span>
        <h1>Dashboard</h1>
        <p>
          Get a clear overview of your inventory and stay on top of stock conditions.
        </p>
      </div>
    </section>

    <!-- LOADING AND ERROR -->
    <div v-if="error" class="dashboard-state error-message">
      {{ error }}
    </div>

    <div v-else-if="loading" class="dashboard-state">
      Loading inventory data...
    </div>

    <template v-else>

      <!-- KPI CARDS -->
      <section class="dashboard-kpi-grid">

        <article class="dashboard-kpi-card">
          <div class="kpi-card-top">
            <span>Total Items</span>
            <span class="kpi-symbol red-symbol">▤</span>
          </div>
          <strong>{{ formatNumber(totalBarang) }}</strong>
          <p>Registered inventory items</p>
        </article>

        <article class="dashboard-kpi-card">
          <div class="kpi-card-top">
            <span>Low & Out of Stock</span>
            <span class="kpi-symbol orange-symbol">!</span>
          </div>
          <strong>{{ formatNumber(stokMenipisHabis) }}</strong>
          <p>Items requiring attention</p>
        </article>

        <article class="dashboard-kpi-card">
          <div class="kpi-card-top">
            <span>Total Categories</span>
            <span class="kpi-symbol peach-symbol">▦</span>
          </div>
          <strong>{{ formatNumber(jumlahKategori) }}</strong>
          <p>Inventory categories</p>
        </article>

        <article class="dashboard-kpi-card">
          <div class="kpi-card-top">
            <span>Total Stock Units</span>
            <span class="kpi-symbol dark-symbol">▣</span>
          </div>
          <strong>{{ formatNumber(totalUnit) }}</strong>
          <p>Units across all items</p>
        </article>

      </section>

      <!-- ROW 1 -->
      <section class="dashboard-analytics-grid">

        <!-- STOCK COMPOSITION -->
        <article class="dashboard-panel">
          <div class="panel-heading">
            <div>
              <h2>Stock Composition by Category</h2>
              <p>
                See how each category contributes to your total inventory.
              </p>
            </div>
            <span class="panel-tag">BY UNIT</span>
          </div>

          <div class="category-composition">

            <div
              class="category-donut"
              :style="categoryDonutStyle"
            >
              <div class="category-donut-inner">
                <strong>{{ formatNumber(totalUnit) }}</strong>
                <span>Total Units</span>
              </div>
            </div>

            <!-- LEGEND BELOW DONUT -->
            <div class="category-legend">
              <div
                v-for="(item, index) in categorySummary"
                :key="item.nama"
                class="category-legend-item"
              >
                <span
                  class="legend-color"
                  :style="{
                    background: categoryColors[index % categoryColors.length]
                  }"
                ></span>

                <div class="category-legend-info">
                  <span class="category-legend-name">
                    {{ categoryLabel(item.nama) }}
                  </span>

                  <div class="category-legend-value">
                    <strong>
                      {{ formatNumber(item.totalUnit) }}
                    </strong>
                    <small>
                      {{ totalUnit
                        ? Math.round(item.totalUnit / totalUnit * 100)
                        : 0 }}%
                    </small>
                  </div>
                </div>
              </div>
            </div>

          </div>
        </article>

        <!-- LOCATION DISTRIBUTION -->
        <article class="dashboard-panel">
          <div class="panel-heading">
            <div>
              <h2>Stock Condition by Warehouse Area</h2>
              <p>
                Compare available stock and items that need replenishment.
              </p>
            </div>
            <span class="panel-tag">BY AREA</span>
          </div>

          <div class="location-legend">
            <span><i class="safe-color"></i> In Stock</span>
            <span><i class="low-color"></i> Low Stock</span>
            <span><i class="empty-color"></i> Out of Stock</span>
          </div>

          <div class="location-chart">
            <div
              v-for="location in locationSummary"
              :key="location.nama"
              class="location-chart-row"
            >
              <div class="location-chart-heading">
                <strong>{{ location.nama }}</strong>
                <span>{{ location.total }} items</span>
              </div>

              <div class="location-stacked-bar">
                <div
                  v-if="location.aman"
                  class="stacked-safe"
                  :style="{ flex: location.aman }"
                ></div>

                <div
                  v-if="location.menipis"
                  class="stacked-low"
                  :style="{ flex: location.menipis }"
                ></div>

                <div
                  v-if="location.habis"
                  class="stacked-empty"
                  :style="{ flex: location.habis }"
                ></div>
              </div>

              <div class="location-chart-detail">
                <span>{{ location.aman }} In Stock</span>
                <span>{{ location.menipis }} Low</span>
                <span>{{ location.habis }} Out</span>
              </div>
            </div>
          </div>
        </article>

      </section>

      <!-- ROW 2 -->
      <section class="dashboard-analytics-grid">

        <!-- HISTOGRAM -->
        <article class="dashboard-panel">
          <div class="panel-heading">
            <div>
              <h2>Stock Quantity Distribution</h2>
              <p>
                Explore how items are distributed across stock ranges.
              </p>
            </div>
            <span class="panel-tag">BY QUANTITY</span>
          </div>

          <div class="histogram">
            <div
              v-for="bucket in stockBuckets"
              :key="bucket.label"
              class="histogram-column"
            >
              <strong>{{ bucket.jumlah }}</strong>

              <div class="histogram-bar-area">
                <div
                  class="histogram-bar"
                  :style="{
                    height: `${bucket.jumlah / maxBucket * 100}%`
                  }"
                ></div>
              </div>

              <span>{{ bucket.label }}</span>
            </div>
          </div>

          <div class="histogram-axis-label">
            Available units per item
          </div>
        </article>

        <!-- TOP 5 -->
        <article class="dashboard-panel">
          <div class="panel-heading">
            <div>
              <h2>Top 5 Items by Stock Volume</h2>
              <p>
                The five items with the highest stock quantities.
              </p>
            </div>
            <span class="panel-tag">TOP 5</span>
          </div>

          <div class="top-stock-list">
            <div
              v-for="(item, index) in topStockItems"
              :key="item.id"
              class="top-stock-item"
            >
              <div class="top-stock-rank">
                {{ index + 1 }}
              </div>

              <div class="top-stock-info">
                <strong>{{ item.nama }}</strong>

                <div class="top-stock-track">
                  <div
                    class="top-stock-fill"
                    :style="{
                      width: `${item.jumlah_stok / maxTopStock * 100}%`
                    }"
                  ></div>
                </div>
              </div>

              <strong class="top-stock-value">
                {{ formatNumber(item.jumlah_stok) }}
                <small>units</small>
              </strong>
            </div>
          </div>
        </article>

      </section>

      <!-- ROW 3: RESTOCK PRIORITY -->
      <section class="dashboard-panel restock-panel">

        <div class="panel-heading">
          <div>
            <h2>Restock Priority</h2>
            <p>
              Items that need replenishment, starting with empty stock.
            </p>
          </div>

          <span class="panel-tag warning-tag">
            {{ restockItems.length }} ITEMS NEED ATTENTION
          </span>
        </div>

        <div class="restock-table-wrapper">
          <table class="restock-table">
            <thead>
              <tr>
                <th>Priority</th>
                <th>Item Name</th>
                <th>Category</th>
                <th>Location</th>
                <th>Remaining Stock</th>
                <th>Status</th>
              </tr>
            </thead>

            <tbody>
              <tr
                v-for="(item, index) in restockItems"
                :key="item.id"
              >
                <td>
                  <span class="priority-number">
                    {{ String(index + 1).padStart(2, '0') }}
                  </span>
                </td>

                <td class="restock-name">
                  {{ item.nama }}
                </td>

                <td>
                  {{ categoryLabel(item.kategori) }}
                </td>

                <td>
                  {{ item.lokasi_gudang }}
                </td>

                <td class="restock-quantity">
                  {{ item.jumlah_stok }} units
                </td>

                <td>
                  <span
                    class="stock-status-badge"
                    :class="{
                      'out-of-stock': item.jumlah_stok === 0,
                      'low-stock': item.jumlah_stok > 0 && item.jumlah_stok <= 10,
                      'in-stock': item.jumlah_stok > 10
                    }"
                  >
                    {{ stockStatus(item.jumlah_stok) }}
                  </span>
                </td>
              </tr>
            </tbody>
          </table>
        </div>

        <div
          v-if="restockItems.length === 0"
          class="empty-state"
        >
          All items have sufficient stock.
        </div>

      </section>

    </template>
  </div>
</template>
