<script setup>
import { Plus, Pencil, Trash2 } from 'lucide-vue-next'

defineProps({
  categoryStats: Array,
})

const emit = defineEmits([
  'open-create-category',
  'open-edit-category',
  'delete-category',
  'open-inventory-category',
])
</script>

<template>
  <div class="page-header">
    <div>
      <h1 class="page-title">Categories</h1>
      <p class="page-subtitle">Click a category card to view its products in Inventory</p>
    </div>
    <button class="btn-primary" @click="emit('open-create-category')"><Plus :size="15" /> Add Category</button>
  </div>
  <div class="category-grid">
    <article
      v-for="c in categoryStats"
      :key="c.id"
      class="category-card"
      @click="emit('open-inventory-category', c.id)"
    >
      <div class="category-card-head">
        <code class="sku-code">{{ c.code }}</code>
        <div class="row-actions" @click.stop>
          <button class="icon-btn" @click="emit('open-edit-category', c)"><Pencil :size="13" /></button>
          <button class="icon-btn danger" @click="emit('delete-category', c)"><Trash2 :size="13" /></button>
        </div>
      </div>
      <h3>{{ c.name }}</h3>
      <p>{{ c.description || 'No description provided.' }}</p>
      <div class="category-metrics">
        <div><span>Products</span><strong>{{ c.product_count }}</strong></div>
        <div><span>Total Stock</span><strong>{{ c.total_stock }}</strong></div>
      </div>
    </article>
  </div>
</template>