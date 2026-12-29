<script setup>
import { Inbox, Clock, CheckCircle2, XCircle, Boxes, Search, FileText, Check } from 'lucide-vue-next'
import { formatDate, reqBadge } from '../../utils/inventoryHelpers'

defineProps({
  stats: Object,
  requests: Array,
  search: String,
  statusFilter: String,
})

const emit = defineEmits([
  'update:search',
  'update:statusFilter',
  'open-detail',
  'approve',
  'open-reject',
])
</script>

<template>
  <div class="page-header">
    <div>
      <h1 class="page-title">Request Management</h1>
      <p class="page-subtitle">Review, approve, reject, and fulfill product requests submitted by Users.</p>
    </div>
  </div>

  <section class="stats-grid" style="grid-template-columns: repeat(auto-fit, minmax(170px, 1fr))">
    <div class="stat-card">
      <div class="stat-head"><span class="stat-label">Total Requests</span><div class="stat-icon"><Inbox :size="16" /></div></div>
      <strong class="stat-value">{{ stats.total }}</strong>
    </div>
    <div class="stat-card">
      <div class="stat-head"><span class="stat-label">Pending Requests</span><div class="stat-icon warn"><Clock :size="16" /></div></div>
      <strong class="stat-value">{{ stats.pending }}</strong>
    </div>
    <div class="stat-card">
      <div class="stat-head"><span class="stat-label">Approved Requests</span><div class="stat-icon cyan"><CheckCircle2 :size="16" /></div></div>
      <strong class="stat-value cyan">{{ stats.approved }}</strong>
    </div>
    <div class="stat-card">
      <div class="stat-head"><span class="stat-label">Rejected Requests</span><div class="stat-icon danger"><XCircle :size="16" /></div></div>
      <strong class="stat-value">{{ stats.rejected }}</strong>
    </div>
    <div class="stat-card">
      <div class="stat-head"><span class="stat-label">Completed Requests</span><div class="stat-icon"><Boxes :size="16" /></div></div>
      <strong class="stat-value lime">{{ stats.completed }}</strong>
    </div>
  </section>

  <section class="panel">
    <div class="toolbar">
      <div class="search-wrap">
        <Search :size="15" class="search-icon" />
        <input
          :value="search"
          @input="emit('update:search', $event.target.value)"
          class="input with-icon"
          placeholder="Search request ID, user, product, or SKU..."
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
            <th>User Name</th>
            <th>Product Name</th>
            <th>Requested Qty</th>
            <th>Request Date</th>
            <th>Status</th>
            <th style="text-align:right">Actions</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="r in requests" :key="r.id" style="cursor:pointer" @click="emit('open-detail', r)">
            <td><code class="sku-code">{{ r.id }}</code></td>
            <td class="text-strong">{{ r.user }}</td>
            <td>{{ r.product_name }}</td>
            <td>{{ r.quantity }}</td>
            <td class="text-muted">{{ formatDate(r.date) }}</td>
            <td><span class="badge" :class="reqBadge(r.status)">{{ r.status }}</span></td>
            <td>
              <div class="row-actions" @click.stop>
                <button class="icon-btn" title="View Details" @click="emit('open-detail', r)"><FileText :size="14" /></button>
                <button
                  v-if="r.status === 'Pending'"
                  class="icon-btn"
                  style="color:var(--accent-primary)"
                  title="Approve Request"
                  @click="emit('approve', r)"
                >
                  <Check :size="14" />
                </button>
                <button
                  v-if="r.status === 'Pending'"
                  class="icon-btn danger"
                  title="Reject Request"
                  @click="emit('open-reject', r)"
                >
                  <XCircle :size="14" />
                </button>
              </div>
            </td>
          </tr>
        </tbody>
      </table>
    </div>
    <div v-else class="empty-state">No product requests found for the selected filter.</div>
  </section>
</template>