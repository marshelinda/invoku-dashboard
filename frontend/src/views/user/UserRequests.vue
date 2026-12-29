<script setup>
import { Plus, Search, FileText, XCircle } from 'lucide-vue-next'
import { formatDate, reqBadge } from '../../utils/inventoryHelpers'

defineProps({
  requests: Array,
  search: String,
  statusFilter: String,
})

const emit = defineEmits([
  'update:search',
  'update:statusFilter',
  'go-catalog',
  'open-detail',
  'cancel-request',
])
</script>

<template>
  <div class="page-header">
    <div>
      <h1 class="page-title">My Requests</h1>
      <p class="page-subtitle">Track the approval and fulfillment status of your submitted requests</p>
    </div>
    <button class="btn-primary" @click="emit('go-catalog')"><Plus :size="15" /> New Request</button>
  </div>

  <section class="panel">
    <div class="toolbar">
      <div class="search-wrap">
        <Search :size="15" class="search-icon" />
        <input
          :value="search"
          @input="emit('update:search', $event.target.value)"
          class="input with-icon"
          placeholder="Search request ID, product, or SKU..."
        />
      </div>
      <select :value="statusFilter" @change="emit('update:statusFilter', $event.target.value)" class="select">
        <option value="All">All Status</option>
        <option value="Pending">Pending</option>
        <option value="Approved">Approved</option>
        <option value="Rejected">Rejected</option>
        <option value="Completed">Completed</option>
      </select>
    </div>

    <div v-if="requests.length" class="table-wrap">
      <table class="data-table">
        <thead>
          <tr>
            <th>Request ID</th>
            <th>Product Name</th>
            <th>SKU</th>
            <th>Requested Qty</th>
            <th>Request Date</th>
            <th>Status</th>
            <th style="text-align:right">Actions</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="r in requests" :key="r.id">
            <td><code class="sku-code">{{ r.id }}</code></td>
            <td class="text-strong">{{ r.product_name }}</td>
            <td class="text-muted">{{ r.sku }}</td>
            <td>{{ r.quantity }}</td>
            <td class="text-muted">{{ formatDate(r.date) }}</td>
            <td><span class="badge" :class="reqBadge(r.status)">{{ r.status }}</span></td>
            <td>
              <div class="row-actions">
                <button class="icon-btn" title="View Details" @click="emit('open-detail', r)"><FileText :size="14" /></button>
                <button
                  v-if="r.status === 'Pending'"
                  class="icon-btn danger"
                  title="Cancel Request"
                  @click="emit('cancel-request', r)"
                >
                  <XCircle :size="14" />
                </button>
              </div>
            </td>
          </tr>
        </tbody>
      </table>
    </div>
    <div v-else class="empty-state">
      No requests found for the selected filter.
    </div>
  </section>
</template>