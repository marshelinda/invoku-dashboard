<script setup>
import { Search, ArrowDownLeft, ArrowUpRight } from 'lucide-vue-next'
import { formatDate } from '../../utils/inventoryHelpers'

defineProps({
  transactions: Array,
  txFilters: Object,
})

const emit = defineEmits(['open-detail'])
</script>

<template>
  <div class="page-header">
    <div>
      <h1 class="page-title">Transaction History</h1>
      <p class="page-subtitle">Inventory transactions associated with your account and approved requests</p>
    </div>
  </div>

  <section class="panel">
    <div class="toolbar">
      <div class="search-wrap">
        <Search :size="15" class="search-icon" />
        <input v-model="txFilters.search" class="input with-icon" placeholder="Search transaction ID, product, or SKU..." />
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
            <th>Product Name</th>
            <th>Transaction Type</th>
            <th>Quantity</th>
            <th>Transaction Date</th>
            <th>Status</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="tx in transactions" :key="tx.id" style="cursor:pointer" @click="emit('open-detail', tx)">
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
    <div v-else class="empty-state">
      You have no transaction history yet. Transactions linked to your approved requests will appear here.
    </div>
  </section>
</template>