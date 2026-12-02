
<script setup>
import { computed } from 'vue'

const props = defineProps({
  categorySummary: {
    type: Array,
    default: () => []
  },
  loading: {
    type: Boolean,
    default: false
  },
  error: {
    type: String,
    default: ''
  }
})

const totalCategories = computed(() => props.categorySummary.length)

const totalItems = computed(() =>
  props.categorySummary.reduce(
    (total, category) => total + category.jumlahBarang,
    0
  )
)

const totalUnits = computed(() =>
  props.categorySummary.reduce(
    (total, category) => total + category.totalUnit,
    0
  )
)

// Translate category names for display only.
// Original backend data remains unchanged.
const categoryTranslations = {
  'Elektronik': 'Electronics',
  'Alat Tulis': 'Stationery',
  'Aksesori': 'Accessories',
  'Perlengkapan': 'Supplies',
  'Kabel': 'Cables',
  'Penyimpanan': 'Storage',
  'Jaringan': 'Networking',
  'Furnitur': 'Furniture'
}

const getCategoryName = (name) => {
  return categoryTranslations[name] || name
}

const getCategoryStatus = (category) => {
  if (category.habis > 0) return 'Out of Stock'
  if (category.menipis > 0) return 'Low Stock'
  return 'Healthy Stock'
}

const getStatusClass = (category) => {
  const status = getCategoryStatus(category)

  if (status === 'Out of Stock') return 'status-empty'
  if (status === 'Low Stock') return 'status-low'
  return 'status-safe'
}

const getStockPercentage = (category) => {
  if (category.jumlahBarang === 0) return 0

  return Math.round(
    (category.aman / category.jumlahBarang) * 100
  )
}

const formatNumber = (value) => {
  return value.toLocaleString('en-US')
}
</script>

<template>
  <section class="categories-page">
    <div class="page-intro">
      <div>
        <h2>Inventory Categories</h2>
        <p>
          Organize and monitor your inventory based on product categories.
        </p>
      </div>
    </div>

    <div class="category-overview">
      <div class="overview-card">
        <div class="overview-icon icon-category">▦</div>
        <div>
          <p>Total Categories</p>
          <h3>{{ totalCategories }}</h3>
        </div>
      </div>

      <div class="overview-card">
        <div class="overview-icon icon-items">▤</div>
        <div>
          <p>Total Items</p>
          <h3>{{ totalItems }}</h3>
        </div>
      </div>

      <div class="overview-card">
        <div class="overview-icon icon-units">▧</div>
        <div>
          <p>Total Stock Units</p>
          <h3>{{ formatNumber(totalUnits) }}</h3>
        </div>
      </div>
    </div>

    <div class="section-heading">
      <div>
        <h3>Category Overview</h3>
        <p>Stock distribution and condition for each category.</p>
      </div>

      <span class="category-count">
        {{ totalCategories }} Categories
      </span>
    </div>

    <div v-if="loading" class="state-message">
      Loading categories...
    </div>

    <div v-else-if="error" class="state-message error-message">
      {{ error }}
    </div>

    <div
      v-else-if="categorySummary.length === 0"
      class="state-message"
    >
      No category data available.
    </div>

    <div v-else class="category-grid">
      <article
        v-for="(category, index) in categorySummary"
        :key="category.nama"
        class="category-card"
      >
        <div class="category-card-top">
          <div class="category-icon">
            {{ ['▣', '▤', '▧', '▥', '▦', '▨', '▩', '▢'][index % 8] }}
          </div>

          <span
            class="category-status"
            :class="getStatusClass(category)"
          >
            {{ getCategoryStatus(category) }}
          </span>
        </div>

        <h3>{{ getCategoryName(category.nama) }}</h3>

        <p class="category-description">
          {{ category.jumlahBarang }} different items
        </p>

        <div class="category-stock">
          <div>
            <span>Total Stock</span>
            <strong>{{ formatNumber(category.totalUnit) }}</strong>
          </div>

          <div>
            <span>Items</span>
            <strong>{{ category.jumlahBarang }}</strong>
          </div>
        </div>

        <div class="stock-progress">
          <div class="progress-label">
            <span>Healthy Stock</span>
            <strong>{{ getStockPercentage(category) }}%</strong>
          </div>

          <div class="progress-track">
            <div
              class="progress-fill"
              :style="{ width: `${getStockPercentage(category)}%` }"
            ></div>
          </div>
        </div>

        <div class="category-status-breakdown">
          <div>
            <span class="breakdown-dot safe"></span>
            Healthy
            <strong>{{ category.aman }}</strong>
          </div>

          <div>
            <span class="breakdown-dot low"></span>
            Low Stock
            <strong>{{ category.menipis }}</strong>
          </div>

          <div>
            <span class="breakdown-dot empty"></span>
            Out of Stock
            <strong>{{ category.habis }}</strong>
          </div>
        </div>
      </article>
    </div>
  </section>
</template>
