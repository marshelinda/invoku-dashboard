<script setup>
import { Plus, Search, Pencil, Trash2 } from 'lucide-vue-next'
import { formatDate } from '../../utils/inventoryHelpers'

defineProps({
  transactions: Array,
  txFilters: Object,
})

const emit = defineEmits(['open-tx-modal', 'edit-transaction', 'delete-transaction'])
</script>

<template>
  <div class="page-header">
    <div>
      <h1 class="page-title">Stock Management</h1>
      <p class="page-subtitle">Record, edit, and review Stock In & Stock Out transactions</p>
    </div>
    <button class="btn-primary" @click="emit('open-tx-modal')"><Plus :size="15" /> Record Stock Transaction</button>
  </div>
  <section class="panel">
    <div class="toolbar">
      <div class="search-wrap">
        <Search :size="15" class="search-icon" />
        <input v-model="txFilters.search" class="input with-icon" placeholder="Search product or SKU..." />
      </div>
      <select v-model="txFilters.type" class="select">
        <option value="">All Types</option>
        <option value="IN">Stock In</option>
        <option value="OUT">Stock Out</option>
      </select>
      <input v-model="txFilters.date" type="date" class="input" />
    </div>
    <div v-if="transactions.length" class="table-wrap">
      <table class="data-table">
        <thead>
          <tr>
            <th>Transaction ID</th>
            <th>Type</th>
            <th>Product</th>
            <th>SKU</th>
            <th>Quantity</th>
            <th>Date</th>
            <th>Note</th>
            <th style="text-align:right">Actions</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="tx in transactions" :key="tx.id">
            <td><code class="sku-code">TRX-{{ String(tx.id).padStart(4, '0') }}</code></td>
            <td><span class="badge" :class="tx.type === 'IN' ? 'success' : 'info'">{{ tx.type === 'IN' ? 'Stock In' : 'Stock Out' }}</span></td>
            <td class="text-strong">{{ tx.product_name }}</td>
            <td class="text-muted">{{ tx.product_sku }}</td>
            <td>{{ tx.quantity }}</td>
            <td class="text-muted">{{ formatDate(tx.created_at) }}</td>
            <td class="text-muted">{{ tx.note || '-' }}</td>
            <td>
              <div class="row-actions">
                <button class="icon-btn" @click="emit('edit-transaction', tx)" title="Edit"><Pencil :size="14" /></button>
                <button class="icon-btn danger" @click="emit('delete-transaction', tx)" title="Delete"><Trash2 :size="14" /></button>
              </div>
            </td>
          </tr>
        </tbody>
      </table>
    </div>
    <div v-else class="empty-state">No transactions match the selected filters.</div>
  </section>
</template>