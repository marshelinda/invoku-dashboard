<script setup>
import { ref, computed, watch, onMounted, onUnmounted } from 'vue'
import api from './services/api'
import { Bell, Search, Menu, X, Sun, Moon } from 'lucide-vue-next'
import {
  LOW_STOCK_THRESHOLD,
  formatDate,
  stockBadge,
  reqBadge,
  exportCsv,
} from './utils/inventoryHelpers'

import LoginView from './components/LoginView.vue'
import ProfileModal from './components/ProfileModal.vue'

import AdminDashboard from './views/admin/AdminDashboard.vue'
import AdminInventory from './views/admin/AdminInventory.vue'
import AdminCategories from './views/admin/AdminCategories.vue'
import AdminStock from './views/admin/AdminStock.vue'
import AdminRequests from './views/admin/AdminRequests.vue'
import AdminReports from './views/admin/AdminReports.vue'

import UserDashboard from './views/user/UserDashboard.vue'
import UserCatalog from './views/user/UserCatalog.vue'
import UserRequests from './views/user/UserRequests.vue'
import UserHistory from './views/user/UserHistory.vue'

// Theme
const theme = ref(localStorage.getItem('invoku_theme') || 'dark')
function applyTheme(t) {
  theme.value = t
  document.documentElement.setAttribute('data-theme', t)
  localStorage.setItem('invoku_theme', t)
}
function toggleTheme() {
  applyTheme(theme.value === 'dark' ? 'light' : 'dark')
}

// Auth
const token = ref(localStorage.getItem('invoku_token') || '')
const user = ref(JSON.parse(localStorage.getItem('invoku_user') || 'null'))
const isAuthenticated = computed(() => Boolean(token.value && user.value))
const isAdmin = computed(() => user.value?.role === 'admin')
const loginLoading = ref(false)
const loginError = ref('')

// Navigation
const activePage = ref('dashboard')
const mobileMenuOpen = ref(false)
const notifOpen = ref(false)
const showProfileModal = ref(false)
const showLogoutConfirm = ref(false)
const globalSearch = ref('')

const adminNav = [
  { id: 'dashboard', label: 'Dashboard' },
  { id: 'inventory', label: 'Inventory' },
  { id: 'categories', label: 'Categories' },
  { id: 'stock', label: 'Stock Management' },
  { id: 'requests', label: 'Requests' },
  { id: 'reports', label: 'Reports' },
]
const userNav = [
  { id: 'dashboard', label: 'Dashboard' },
  { id: 'catalog', label: 'Product Catalog' },
  { id: 'requests', label: 'My Requests' },
  { id: 'history', label: 'Transaction History' },
]
const currentNav = computed(() => (isAdmin.value ? adminNav : userNav))

// Backend Data
const summary = ref({
  stats: {
    total_products: 0,
    total_categories: 0,
    total_stock: 0,
    total_asset_value: 0,
    low_stock_count: 0,
    out_of_stock_count: 0,
    total_transactions: 0,
  },
  recent_transactions: [],
  low_stock_items: [],
})
const outOfStockTotal = ref(0)
const categoryStats = ref([])
const categories = ref([])
const allProducts = ref([])
const products = ref([])
const productMeta = ref({ total: 0, page: 1, limit: 15, total_pages: 1 })
const loadingProducts = ref(false)

// Filters & Views
const inventoryFilters = ref({ search: '', category_id: '', status: 'all' })
const dashboardStatusFilter = ref('in_stock')
const catalogViewMode = ref('grid')

// Stock Movement
const movementRange = ref('weekly')
const movementData = ref({ labels: [], inData: [], outData: [], hasData: false })

// Transactions
const transactions = ref([])
const txMeta = ref({ total: 0, page: 1, limit: 50, total_pages: 1 })
const txFilters = ref({ search: '', type: '', date: '' })
const editingTxId = ref(null)
const selectedTx = ref(null)

// Reports
const reportType = ref('inventory')
const reportSearch = ref('')
const reportCategory = ref('')
const reportDateFrom = ref('')
const reportDateTo = ref('')

const reportProducts = computed(() => {
  const q = reportSearch.value.trim().toLowerCase()
  return allProducts.value.filter((p) => {
    const matchStatus =
      reportType.value === 'low_stock'
        ? p.stock > 0 && p.stock < LOW_STOCK_THRESHOLD
        : reportType.value === 'out_of_stock'
          ? p.stock === 0
          : true
    const matchCat = !reportCategory.value || String(p.category_id) === String(reportCategory.value)
    const matchSearch = !q || p.name.toLowerCase().includes(q) || p.sku.toLowerCase().includes(q)
    return matchStatus && matchCat && matchSearch
  })
})

const reportTransactions = computed(() => {
  const q = reportSearch.value.trim().toLowerCase()
  return transactions.value.filter((tx) => {
    const d = (tx.created_at || '').slice(0, 10)
    const okFrom = !reportDateFrom.value || d >= reportDateFrom.value
    const okTo = !reportDateTo.value || d <= reportDateTo.value
    const matchSearch =
      !q ||
      (tx.product_name || '').toLowerCase().includes(q) ||
      (tx.product_sku || '').toLowerCase().includes(q)
    const prod = allProducts.value.find((p) => p.sku === tx.product_sku)
    const matchCat = !reportCategory.value || (prod && String(prod.category_id) === String(reportCategory.value))
    return okFrom && okTo && matchSearch && matchCat
  })
})

// Requests (Shared state User <-> Admin)
const userRequests = ref(JSON.parse(localStorage.getItem('invoku_requests') || '[]'))
const requestFilter = ref('All')
const requestSearch = ref('')
const selectedRequest = ref(null)

const adminRequestFilter = ref('All')
const adminRequestSearch = ref('')
const selectedAdminRequest = ref(null)
const rejectReason = ref('')
const showRejectBox = ref(false)
const adminReqError = ref('')
const adminReqLoading = ref(false)

function persistRequests() {
  localStorage.setItem('invoku_requests', JSON.stringify(userRequests.value))
}

const myRequests = computed(() => {
  const currentUsername = user.value?.username || ''
  return userRequests.value.filter((r) => r.user === currentUsername)
})

const filteredMyRequests = computed(() => {
  const q = requestSearch.value.trim().toLowerCase()
  return myRequests.value.filter((r) => {
    const matchStatus = requestFilter.value === 'All' || r.status === requestFilter.value
    const matchSearch =
      !q ||
      (r.id || '').toLowerCase().includes(q) ||
      (r.product_name || '').toLowerCase().includes(q) ||
      (r.sku || '').toLowerCase().includes(q)
    return matchStatus && matchSearch
  })
})

const userStats = computed(() => ({
  pending: myRequests.value.filter((r) => r.status === 'Pending').length,
  approved: myRequests.value.filter((r) => r.status === 'Approved').length,
  rejected: myRequests.value.filter((r) => r.status === 'Rejected').length,
  completed: myRequests.value.filter((r) => r.status === 'Completed').length,
}))

const adminRequestStats = computed(() => ({
  total: userRequests.value.length,
  pending: userRequests.value.filter((r) => r.status === 'Pending').length,
  approved: userRequests.value.filter((r) => r.status === 'Approved').length,
  rejected: userRequests.value.filter((r) => r.status === 'Rejected').length,
  completed: userRequests.value.filter((r) => r.status === 'Completed').length,
}))

const filteredAdminRequests = computed(() => {
  const q = adminRequestSearch.value.trim().toLowerCase()
  return userRequests.value.filter((r) => {
    const matchStatus = adminRequestFilter.value === 'All' || r.status === adminRequestFilter.value
    const matchSearch =
      !q ||
      (r.id || '').toLowerCase().includes(q) ||
      (r.user || '').toLowerCase().includes(q) ||
      (r.product_name || '').toLowerCase().includes(q) ||
      (r.sku || '').toLowerCase().includes(q)
    return matchStatus && matchSearch
  })
})

function getAvailableStockForRequest(req) {
  const p = allProducts.value.find((item) => item.id === req?.product_id || item.sku === req?.sku)
  return p ? p.stock : 0
}

// Filtered Transactions
const filteredTransactions = computed(() => {
  const q = txFilters.value.search.trim().toLowerCase()
  return transactions.value.filter((tx) => {
    const matchType = !txFilters.value.type || tx.type === txFilters.value.type
    const matchDate = !txFilters.value.date || (tx.created_at || '').startsWith(txFilters.value.date)
    const matchSearch = !q || (tx.product_name || '').toLowerCase().includes(q) || (tx.product_sku || '').toLowerCase().includes(q)
    return matchType && matchDate && matchSearch
  })
})

const myTransactions = computed(() => {
  const currentUsername = user.value?.username || ''
  const currentUserId = user.value?.id
  const mySkus = new Set(
    myRequests.value
      .filter((r) => r.status === 'Approved' || r.status === 'Completed')
      .map((r) => r.sku)
  )
  return transactions.value.filter(
    (tx) =>
      (tx.user_id && currentUserId && tx.user_id === currentUserId) ||
      (tx.username && tx.username === currentUsername) ||
      mySkus.has(tx.product_sku)
  )
})

const filteredMyTransactions = computed(() => {
  const q = txFilters.value.search.trim().toLowerCase()
  return myTransactions.value.filter((tx) => {
    const matchType = !txFilters.value.type || tx.type === txFilters.value.type
    const matchDate = !txFilters.value.date || (tx.created_at || '').startsWith(txFilters.value.date)
    const matchSearch =
      !q ||
      (tx.product_name || '').toLowerCase().includes(q) ||
      (tx.product_sku || '').toLowerCase().includes(q) ||
      `TRX-${String(tx.id).padStart(4, '0')}`.toLowerCase().includes(q)
    return matchType && matchDate && matchSearch
  })
})

// Modals state
const showProductModal = ref(false)
const editingProductId = ref(null)
const productSaving = ref(false)
const productError = ref('')
const productForm = ref({ sku: '', name: '', category_id: '', stock: 0, min_stock: LOW_STOCK_THRESHOLD, price: '', unit: 'Unit', location: '' })

const showCategoryModal = ref(false)
const editingCategoryId = ref(null)
const categoryForm = ref({ code: '', name: '', description: '' })

const showTxModal = ref(false)
const txSaving = ref(false)
const txError = ref('')
const txForm = ref({ product_id: '', type: 'IN', quantity: 1, note: '' })

const selectedProduct = ref(null)
const requestQty = ref(1)
const requestNote = ref('')
const requestError = ref('')

// Notifications & Toast
const dynamicNotifs = ref([])
function pushNotif(text, time = 'Just now', target = null) {
  dynamicNotifs.value.unshift({ id: Date.now() + Math.random(), text, time, target })
}
const allNotifications = computed(() => {
  if (isAdmin.value) {
    const pendingReqs = userRequests.value
      .filter((r) => r.status === 'Pending')
      .slice(0, 3)
      .map((r) => ({
        id: `adm-req-${r.id}`,
        text: `New request ${r.id} from ${r.user}: ${r.product_name} (${r.quantity})`,
        time: r.date,
        target: { page: 'requests', requestId: r.id },
      }))
    const low = summary.value.low_stock_items.slice(0, 2).map((i) => ({
      id: `low-${i.id}`,
      text: `Low stock: ${i.name} (${i.stock} left)`,
      time: `SKU ${i.sku}`,
      target: { page: 'inventory', status: 'low_stock' },
    }))
    return [...dynamicNotifs.value.slice(0, 2), ...pendingReqs, ...low]
  }
  const reqNotifs = myRequests.value.slice(0, 4).map((r) => ({
    id: `req-${r.id}`,
    text: `Request ${r.id} (${r.product_name}) — ${r.status}`,
    time: r.date,
    target: { page: 'requests', requestId: r.id },
  }))
  return [...dynamicNotifs.value.slice(0, 2), ...reqNotifs]
})

function handleNotifClick(n) {
  notifOpen.value = false
  if (!n.target) return
  if (n.target.page === 'inventory' && n.target.status) {
    openInventoryWithStatus(n.target.status)
  } else if (n.target.page === 'requests') {
    goPage('requests')
    if (n.target.requestId) {
      const targetList = isAdmin.value ? userRequests.value : myRequests.value
      const found = targetList.find((r) => r.id === n.target.requestId)
      if (found) {
        if (isAdmin.value) openAdminRequestDetail(found)
        else selectedRequest.value = found
      }
    }
  } else {
    goPage(n.target.page)
  }
}

const toast = ref({ show: false, message: '', type: 'success' })
function showToast(message, type = 'success') {
  toast.value = { show: true, message, type }
  setTimeout(() => {
    toast.value.show = false
  }, 3200)
}

// Computed Helpers
const donutColors = computed(() =>
  theme.value === 'dark'
    ? ['#B7FF35', '#00D9FF', '#FFBD59', '#9B87F5', '#FF657A', '#64D8B3']
    : ['#648D45', '#268A9C', '#C27B12', '#6C5CE7', '#C93A4E', '#3A9A78']
)
const outOfStockCount = computed(() => {
  if (typeof summary.value.stats.out_of_stock_count === 'number' && summary.value.stats.out_of_stock_count > 0) {
    return summary.value.stats.out_of_stock_count
  }
  return outOfStockTotal.value
})
const dashboardStatusItems = computed(() => {
  if (dashboardStatusFilter.value === 'out_of_stock') return allProducts.value.filter((p) => p.stock === 0).slice(0, 8)
  if (dashboardStatusFilter.value === 'low_stock') return allProducts.value.filter((p) => p.stock > 0 && p.stock < LOW_STOCK_THRESHOLD).slice(0, 8)
  return allProducts.value.filter((p) => p.stock >= LOW_STOCK_THRESHOLD).slice(0, 8)
})
const todayLabel = computed(() =>
  new Date().toLocaleDateString('en-US', { weekday: 'short', day: 'numeric', month: 'short', year: 'numeric' })
)

// Watchers
watch(movementRange, () => {
  if (isAdmin.value) fetchMovement()
})
watch(
  inventoryFilters,
  () => {
    if (activePage.value === 'inventory' || activePage.value === 'catalog') {
      fetchProducts(1)
    }
  },
  { deep: true }
)

// Navigation
function goPage(id) {
  activePage.value = id
  mobileMenuOpen.value = false
  notifOpen.value = false
  if (id === 'dashboard') loadAllData()
  if (id === 'inventory' || id === 'catalog') fetchProducts(1)
  if (id === 'categories') fetchCategoryStats()
  if (id === 'stock' || id === 'history') fetchTransactions(1)
  if (id === 'requests' && isAdmin.value) fetchAllProducts()
  if (id === 'reports') Promise.all([fetchAllProducts(), fetchTransactions(1), fetchDashboard()])
}
function openInventoryWithCategory(categoryId) {
  inventoryFilters.value.category_id = categoryId
  inventoryFilters.value.status = 'all'
  activePage.value = isAdmin.value ? 'inventory' : 'catalog'
  fetchProducts(1)
}
function openInventoryWithStatus(status) {
  inventoryFilters.value.status = status
  inventoryFilters.value.category_id = ''
  activePage.value = isAdmin.value ? 'inventory' : 'catalog'
  fetchProducts(1)
}
function openRequestsWithFilter(status) {
  requestFilter.value = status
  goPage('requests')
}
function openAdminRequestsPending() {
  adminRequestFilter.value = 'Pending'
  goPage('requests')
}
function handleGlobalSearch() {
  inventoryFilters.value.search = globalSearch.value
  goPage(isAdmin.value ? 'inventory' : 'catalog')
}

// Auth
async function handleLogin(credentials) {
  loginError.value = ''
  loginLoading.value = true
  try {
    const { data } = await api.post('/api/auth/login', credentials)
    token.value = data.access_token
    user.value = data.user
    localStorage.setItem('invoku_token', data.access_token)
    localStorage.setItem('invoku_user', JSON.stringify(data.user))
    activePage.value = 'dashboard'
    await loadAllData()
  } catch (err) {
    loginError.value = err.response?.data?.detail || 'Invalid email or password.'
  } finally {
    loginLoading.value = false
  }
}
function handleSaveProfile(updated) {
  user.value = { ...user.value, ...updated }
  localStorage.setItem('invoku_user', JSON.stringify(user.value))
  showToast('Profile information updated.')
}
function confirmLogout() {
  showLogoutConfirm.value = false
  showProfileModal.value = false
  token.value = ''
  user.value = null
  localStorage.removeItem('invoku_token')
  localStorage.removeItem('invoku_user')
}

// API Fetchers
async function fetchDashboard() {
  const { data } = await api.get('/api/dashboard/summary')
  summary.value = data
}
async function fetchOutOfStockCount() {
  const { data } = await api.get('/api/products/', { params: { page: 1, limit: 1, status: 'out_of_stock' } })
  outOfStockTotal.value = data.total ?? 0
}
async function fetchMovement() {
  const { data } = await api.get('/api/dashboard/movement', { params: { range: movementRange.value } })
  movementData.value = data
}
async function fetchCategoryStats() {
  const { data } = await api.get('/api/dashboard/categories')
  categoryStats.value = data
}
async function fetchCategories() {
  const { data } = await api.get('/api/categories/')
  categories.value = data
}
async function fetchAllProducts() {
  const { data } = await api.get('/api/products/', { params: { page: 1, limit: 100 } })
  allProducts.value = data.items || []
}
async function fetchProducts(page = 1) {
  loadingProducts.value = true
  try {
    const params = { page, limit: productMeta.value.limit }
    if (inventoryFilters.value.search.trim()) params.search = inventoryFilters.value.search.trim()
    if (inventoryFilters.value.category_id) params.category_id = inventoryFilters.value.category_id
    if (inventoryFilters.value.status && inventoryFilters.value.status !== 'all') {
      params.status = inventoryFilters.value.status
    }
    const { data } = await api.get('/api/products/', { params })
    products.value = data.items || []
    productMeta.value = { total: data.total, page: data.page, limit: data.limit, total_pages: data.total_pages }
  } finally {
    loadingProducts.value = false
  }
}
async function fetchTransactions(page = 1) {
  const { data } = await api.get('/api/transactions/', { params: { page, limit: txMeta.value.limit } })
  transactions.value = data.items || []
  txMeta.value = { total: data.total, page: data.page, limit: data.limit, total_pages: data.total_pages }
}
async function loadAllData() {
  await Promise.all([
    fetchDashboard(),
    fetchCategories(),
    fetchCategoryStats(),
    fetchAllProducts(),
    fetchOutOfStockCount(),
    fetchProducts(1),
    fetchTransactions(1),
    fetchMovement(),
  ])
}

// Product CRUD
function openCreateProduct() {
  editingProductId.value = null
  productError.value = ''
  productForm.value = { sku: 'AUTO', name: '', category_id: categories.value[0]?.id || '', stock: 0, min_stock: LOW_STOCK_THRESHOLD, price: '', unit: 'Unit', location: '' }
  showProductModal.value = true
}
function openEditProduct(p) {
  editingProductId.value = p.id
  productError.value = ''
  productForm.value = { sku: p.sku, name: p.name, category_id: p.category_id, stock: p.stock, min_stock: LOW_STOCK_THRESHOLD, price: Number(p.price), unit: p.unit || 'Unit', location: p.location || '' }
  showProductModal.value = true
}
async function saveProduct() {
  productError.value = ''
  if (!productForm.value.name.trim()) { productError.value = 'Product name is required.'; return }
  if (!productForm.value.price || Number(productForm.value.price) <= 0) { productError.value = 'Price must be greater than 0.'; return }
  productSaving.value = true
  try {
    const payload = {
      sku: editingProductId.value ? productForm.value.sku : 'AUTO',
      name: productForm.value.name.trim(),
      category_id: Number(productForm.value.category_id),
      stock: Number(productForm.value.stock) || 0,
      min_stock: LOW_STOCK_THRESHOLD,
      price: Number(productForm.value.price),
      unit: productForm.value.unit || 'Unit',
      location: productForm.value.location || '',
    }
    if (editingProductId.value) {
      await api.put(`/api/products/${editingProductId.value}`, payload)
      showToast('Product updated.')
    } else {
      const { data } = await api.post('/api/products/', payload)
      showToast(`Product ${data?.sku || ''} added!`)
    }
    showProductModal.value = false
    await loadAllData()
  } catch (err) {
    productError.value = err.response?.data?.detail || 'Failed to save product.'
    showToast(productError.value, 'error')
  } finally {
    productSaving.value = false
  }
}
async function deleteProduct(p) {
  if (!confirm(`Delete "${p.name}"?`)) return
  try {
    await api.delete(`/api/products/${p.id}`)
    showToast('Product deleted.')
    await loadAllData()
  } catch (err) {
    showToast(err.response?.data?.detail || 'Failed to delete product.', 'error')
  }
}

// Category CRUD
function openCreateCategory() {
  editingCategoryId.value = null
  categoryForm.value = { code: '', name: '', description: '' }
  showCategoryModal.value = true
}
function openEditCategory(c) {
  editingCategoryId.value = c.id
  categoryForm.value = { code: c.code, name: c.name, description: c.description || '' }
  showCategoryModal.value = true
}
async function saveCategory() {
  try {
    if (editingCategoryId.value) {
      await api.put(`/api/categories/${editingCategoryId.value}`, categoryForm.value)
      showToast('Category updated.')
    } else {
      await api.post('/api/categories/', categoryForm.value)
      showToast('Category created.')
    }
    showCategoryModal.value = false
    await Promise.all([fetchCategories(), fetchCategoryStats()])
  } catch (err) {
    showToast(err.response?.data?.detail || 'Failed to save category.', 'error')
  }
}
async function deleteCategory(c) {
  if (c.product_count > 0) { showToast('Cannot delete a category that still has products.', 'error'); return }
  if (!confirm(`Delete category "${c.name}"?`)) return
  try {
    await api.delete(`/api/categories/${c.id}`)
    showToast('Category deleted.')
    await Promise.all([fetchCategories(), fetchCategoryStats()])
  } catch (err) {
    showToast(err.response?.data?.detail || 'Failed to delete category.', 'error')
  }
}

// Stock Transactions
function openTxModal(p = null) {
  editingTxId.value = null
  txError.value = ''
  txForm.value = { product_id: p?.id || allProducts.value[0]?.id || '', type: 'IN', quantity: 1, note: '' }
  showTxModal.value = true
}
function editTransaction(tx) {
  editingTxId.value = tx.id
  txError.value = ''
  txForm.value = {
    product_id: tx.product_id || allProducts.value.find((p) => p.sku === tx.product_sku)?.id || '',
    type: tx.type,
    quantity: tx.quantity,
    note: tx.note || '',
  }
  showTxModal.value = true
}
async function saveTransaction() {
  txError.value = ''
  if (!txForm.value.product_id || !txForm.value.quantity || txForm.value.quantity < 1) {
    txError.value = 'Please select a product and enter a valid quantity (>= 1).'
    return
  }
  txSaving.value = true
  try {
    if (editingTxId.value) {
      await api.put(`/api/transactions/${editingTxId.value}`, {
        product_id: Number(txForm.value.product_id),
        type: txForm.value.type,
        quantity: Number(txForm.value.quantity),
        note: txForm.value.note || '',
      })
      showToast('Transaction updated successfully.')
    } else {
      await api.post('/api/transactions/', {
        product_id: Number(txForm.value.product_id),
        type: txForm.value.type,
        quantity: Number(txForm.value.quantity),
        note: txForm.value.note || '',
      })
      showToast(`Stock ${txForm.value.type === 'IN' ? 'In' : 'Out'} transaction saved!`)
      pushNotif(`Stock ${txForm.value.type} (${txForm.value.quantity} units) saved`)
    }
    showTxModal.value = false
    editingTxId.value = null
    await loadAllData()
  } catch (err) {
    txError.value = err.response?.data?.detail || 'Failed to save transaction.'
    showToast(txError.value, 'error')
  } finally {
    txSaving.value = false
  }
}
async function deleteTransaction(tx) {
  if (!confirm(`Delete transaction TRX-${String(tx.id).padStart(4, '0')}?`)) return
  try {
    await api.delete(`/api/transactions/${tx.id}`)
    showToast('Transaction deleted.')
    await loadAllData()
  } catch (err) {
    showToast(err.response?.data?.detail || 'Failed to delete transaction.', 'error')
  }
}

// Report Export
function handleExportReport() {
  if (reportType.value === 'movement') {
    exportCsv(
      'invoku-stock-movement-report.csv',
      ['Transaction ID', 'Product Name', 'Transaction Type', 'Quantity', 'Date', 'Status'],
      reportTransactions.value.map((t) => [`TRX-${String(t.id).padStart(4, '0')}`, t.product_name, t.type === 'IN' ? 'Stock In' : 'Stock Out', t.quantity, formatDate(t.created_at), 'Completed'])
    )
    showToast('Exported invoku-stock-movement-report.csv')
    return
  }
  if (reportType.value === 'inventory') {
    exportCsv(
      'invoku-current-inventory-report.csv',
      ['SKU', 'Product Name', 'Category', 'Current Stock', 'Price', 'Total Stock Value', 'Status'],
      reportProducts.value.map((p) => [p.sku, p.name, p.category?.name || '-', p.stock, p.price, p.stock * p.price, stockBadge(p.stock).label])
    )
    showToast('Exported invoku-current-inventory-report.csv')
    return
  }
  exportCsv(
    `invoku-${reportType.value}-report.csv`,
    ['SKU', 'Product Name', 'Category', 'Current Stock', 'Stock Status'],
    reportProducts.value.map((p) => [p.sku, p.name, p.category?.name || '-', p.stock, stockBadge(p.stock).label])
  )
  showToast(`Exported invoku-${reportType.value}-report.csv`)
}

// Admin Request Actions
function openAdminRequestDetail(req, openReject = false) {
  selectedAdminRequest.value = req
  rejectReason.value = ''
  showRejectBox.value = openReject
  adminReqError.value = ''
}
function approveAdminRequest(req) {
  adminReqError.value = ''
  if (!req || req.status !== 'Pending') return
  const available = getAvailableStockForRequest(req)
  if (req.quantity > available) {
    adminReqError.value = `Cannot approve: Requested quantity (${req.quantity}) exceeds available stock (${available}).`
    showToast(adminReqError.value, 'error')
    return
  }
  const idx = userRequests.value.findIndex((r) => r.id === req.id)
  if (idx === -1) return
  const updated = {
    ...userRequests.value[idx],
    status: 'Approved',
    history: [
      ...(userRequests.value[idx].history || []),
      { status: 'Approved', date: new Date().toISOString().slice(0, 10), note: `Approved by Admin (${user.value?.username || 'admin'}). Ready for stock fulfillment.` },
    ],
  }
  userRequests.value[idx] = updated
  persistRequests()
  selectedAdminRequest.value = updated
  pushNotif(`Request ${req.id} approved. Proceed to fulfillment when ready.`, 'Just now', { page: 'requests', requestId: req.id })
  showToast(`Request ${req.id} approved. Stock is not deducted until fulfilled.`)
}
function confirmRejectAdminRequest(req) {
  adminReqError.value = ''
  if (!req || req.status !== 'Pending') return
  if (!rejectReason.value.trim()) { adminReqError.value = 'Rejection reason is required.'; return }
  const idx = userRequests.value.findIndex((r) => r.id === req.id)
  if (idx === -1) return
  const updated = {
    ...userRequests.value[idx],
    status: 'Rejected',
    rejection_reason: rejectReason.value.trim(),
    history: [
      ...(userRequests.value[idx].history || []),
      { status: 'Rejected', date: new Date().toISOString().slice(0, 10), note: `Rejected by Admin: ${rejectReason.value.trim()}` },
    ],
  }
  userRequests.value[idx] = updated
  persistRequests()
  selectedAdminRequest.value = updated
  showRejectBox.value = false
  rejectReason.value = ''
  pushNotif(`Request ${req.id} was rejected.`, 'Just now', { page: 'requests', requestId: req.id })
  showToast(`Request ${req.id} rejected.`)
}
async function fulfillAdminRequest(req) {
  adminReqError.value = ''
  if (!req || req.status !== 'Approved') return
  if (req.fulfilled_tx_id) { adminReqError.value = 'This request has already been fulfilled.'; return }
  const prod = allProducts.value.find((p) => p.id === req.product_id || p.sku === req.sku)
  if (!prod) { adminReqError.value = 'Product not found in current inventory.'; return }
  if (req.quantity > prod.stock) {
    adminReqError.value = `Cannot fulfill: Requested quantity (${req.quantity}) exceeds available stock (${prod.stock}).`
    return
  }
  adminReqLoading.value = true
  try {
    const { data: tx } = await api.post('/api/transactions/', {
      product_id: prod.id,
      type: 'OUT',
      quantity: Number(req.quantity),
      note: `Fulfilled request ${req.id} for ${req.user}`,
    })
    const idx = userRequests.value.findIndex((r) => r.id === req.id)
    if (idx !== -1) {
      const updated = {
        ...userRequests.value[idx],
        status: 'Completed',
        fulfilled_tx_id: tx?.id || `TRX-${Date.now()}`,
        history: [
          ...(userRequests.value[idx].history || []),
          { status: 'Completed', date: new Date().toISOString().slice(0, 10), note: `Fulfilled via Stock Out transaction ${tx?.id ? `TRX-${String(tx.id).padStart(4, '0')}` : ''}.` },
        ],
      }
      userRequests.value[idx] = updated
      persistRequests()
      selectedAdminRequest.value = updated
    }
    showToast(`Request ${req.id} fulfilled & stock deducted!`)
    pushNotif(`Request ${req.id} completed.`, 'Just now', { page: 'requests', requestId: req.id })
    await loadAllData()
  } catch (err) {
    adminReqError.value = err.response?.data?.detail || 'Failed to record Stock Out transaction.'
    showToast(adminReqError.value, 'error')
  } finally {
    adminReqLoading.value = false
  }
}

// User Product Request Actions
function openProductDetail(p) {
  selectedProduct.value = p
  requestQty.value = 1
  requestNote.value = ''
  requestError.value = ''
}
function submitProductRequest() {
  requestError.value = ''
  if (!selectedProduct.value) return
  if (selectedProduct.value.stock <= 0) { requestError.value = 'This product is currently out of stock.'; return }
  if (!requestQty.value || requestQty.value < 1) { requestError.value = 'Requested quantity must be at least 1.'; return }
  if (requestQty.value > selectedProduct.value.stock) {
    requestError.value = `Quantity cannot exceed available stock (${selectedProduct.value.stock}).`
    return
  }
  const nextId = `REQ-${1001 + userRequests.value.length}`
  const newReq = {
    id: nextId,
    product_id: selectedProduct.value.id,
    product_name: selectedProduct.value.name,
    sku: selectedProduct.value.sku,
    category: selectedProduct.value.category?.name || '-',
    quantity: Number(requestQty.value),
    note: requestNote.value.trim(),
    date: new Date().toISOString().slice(0, 10),
    status: 'Pending',
    user: user.value?.username || 'staff_gudang',
    history: [{ status: 'Pending', date: new Date().toISOString().slice(0, 10), note: 'Request submitted and waiting for Admin approval.' }],
  }
  userRequests.value.unshift(newReq)
  persistRequests()
  pushNotif(`Request ${nextId} submitted for ${newReq.product_name}.`, 'Just now', { page: 'requests', requestId: nextId })
  showToast(`Request ${nextId} submitted successfully!`)
  selectedProduct.value = null
}
function cancelPendingRequest(req) {
  if (req.status !== 'Pending') return
  if (!confirm(`Cancel request ${req.id} for "${req.product_name}"?`)) return
  userRequests.value = userRequests.value.filter((r) => r.id !== req.id)
  persistRequests()
  if (selectedRequest.value?.id === req.id) selectedRequest.value = null
  showToast(`Request ${req.id} cancelled.`)
}

function handleDocClick(e) {
  if (!e.target.closest('.dropdown-wrap')) notifOpen.value = false
}
const onUnauthorized = () => confirmLogout()

onMounted(async () => {
  document.documentElement.setAttribute('data-theme', theme.value)
  document.addEventListener('click', handleDocClick)
  window.addEventListener('invoku:unauthorized', onUnauthorized)
  if (isAuthenticated.value) await loadAllData()
})
onUnmounted(() => {
  document.removeEventListener('click', handleDocClick)
  window.removeEventListener('invoku:unauthorized', onUnauthorized)
})
</script>

<template>
  <div v-if="toast.show" class="toast" :class="toast.type">{{ toast.message }}</div>

  <LoginView v-if="!isAuthenticated" :loading="loginLoading" :error="loginError" @login="handleLogin" />

  <div v-else class="app-shell">
    <header class="topbar-nav">
      <div class="nav-left" @click="goPage('dashboard')">
        <div class="logo-mark">IV</div>
        <span class="nav-brand-name">INVOKU</span>
        <span class="nav-role-tag">{{ isAdmin ? 'Admin' : 'User' }}</span>
      </div>

      <nav class="nav-center">
        <button
          v-for="item in currentNav"
          :key="item.id"
          class="nav-link"
          :class="{ active: activePage === item.id }"
          @click="goPage(item.id)"
        >
          {{ item.label }}
        </button>
      </nav>

      <div class="nav-search">
        <Search :size="14" class="search-icon" />
        <input v-model="globalSearch" @keyup.enter="handleGlobalSearch" placeholder="Search SKU / product..." />
      </div>

      <div class="nav-right">
        <button class="nav-icon-btn" @click="toggleTheme" :title="theme === 'dark' ? 'Switch to Light Mode' : 'Switch to Dark Mode'">
          <Sun v-if="theme === 'dark'" :size="16" />
          <Moon v-else :size="16" />
        </button>

        <div class="dropdown-wrap">
          <button class="nav-icon-btn" @click.stop="notifOpen = !notifOpen" title="Notifications">
            <Bell :size="16" />
            <span v-if="allNotifications.length" class="notif-dot"></span>
          </button>
          <div v-if="notifOpen" class="notif-popover">
            <h4>Notifications</h4>
            <div v-if="allNotifications.length">
              <div v-for="n in allNotifications" :key="n.id" class="notif-item" style="cursor:pointer" @click="handleNotifClick(n)">
                <p>{{ n.text }}</p>
                <span>{{ n.time }}</span>
              </div>
            </div>
            <div v-else class="notif-item"><p class="text-muted">No new notifications.</p></div>
          </div>
        </div>

        <button class="profile-trigger" @click="showProfileModal = true">
          <div class="avatar">{{ user.username?.slice(0, 2).toUpperCase() }}</div>
          <span class="profile-name">{{ user.username }}</span>
        </button>

        <button class="mobile-toggle" @click="mobileMenuOpen = !mobileMenuOpen">
          <X v-if="mobileMenuOpen" :size="18" />
          <Menu v-else :size="18" />
        </button>
      </div>
    </header>

    <nav class="mobile-menu" :class="{ open: mobileMenuOpen }">
      <button v-for="item in currentNav" :key="item.id" class="nav-link" :class="{ active: activePage === item.id }" @click="goPage(item.id)">
        {{ item.label }}
      </button>
    </nav>

    <main class="main-container">
      <!-- ADMIN PAGES -->
      <template v-if="isAdmin">
        <AdminDashboard
          v-if="activePage === 'dashboard'"
          :theme="theme"
          :today-label="todayLabel"
          :summary="summary"
          :out-of-stock-count="outOfStockCount"
          :admin-request-stats="adminRequestStats"
          v-model:movement-range="movementRange"
          :movement-data="movementData"
          :category-stats="categoryStats"
          :donut-colors="donutColors"
          v-model:dashboard-status-filter="dashboardStatusFilter"
          :dashboard-status-items="dashboardStatusItems"
          :user-requests="userRequests"
          @go-page="goPage"
          @open-create-product="openCreateProduct"
          @open-inventory-status="openInventoryWithStatus"
          @open-inventory-category="openInventoryWithCategory"
          @open-admin-requests-pending="openAdminRequestsPending"
          @open-admin-request-detail="(r) => { goPage('requests'); openAdminRequestDetail(r) }"
        />
        <AdminInventory
          v-else-if="activePage === 'inventory'"
          :products="products"
          :product-meta="productMeta"
          :loading-products="loadingProducts"
          :categories="categories"
          :filters="inventoryFilters"
          @open-tx-modal="openTxModal"
          @open-create-product="openCreateProduct"
          @open-edit-product="openEditProduct"
          @delete-product="deleteProduct"
          @fetch-products="fetchProducts"
        />
        <AdminCategories
          v-else-if="activePage === 'categories'"
          :category-stats="categoryStats"
          @open-create-category="openCreateCategory"
          @open-edit-category="openEditCategory"
          @delete-category="deleteCategory"
          @open-inventory-category="openInventoryWithCategory"
        />
        <AdminStock
          v-else-if="activePage === 'stock'"
          :transactions="filteredTransactions"
          :tx-filters="txFilters"
          @open-tx-modal="openTxModal"
          @edit-transaction="editTransaction"
          @delete-transaction="deleteTransaction"
        />
        <AdminRequests
          v-else-if="activePage === 'requests'"
          :stats="adminRequestStats"
          :requests="filteredAdminRequests"
          v-model:search="adminRequestSearch"
          v-model:status-filter="adminRequestFilter"
          @open-detail="(r) => openAdminRequestDetail(r, false)"
          @approve="approveAdminRequest"
          @open-reject="(r) => openAdminRequestDetail(r, true)"
        />
        <AdminReports
          v-else-if="activePage === 'reports'"
          :summary="summary"
          :categories="categories"
          v-model:report-type="reportType"
          v-model:report-search="reportSearch"
          v-model:report-category="reportCategory"
          v-model:report-date-from="reportDateFrom"
          v-model:report-date-to="reportDateTo"
          :report-products="reportProducts"
          :report-transactions="reportTransactions"
          @export-csv="handleExportReport"
        />
      </template>

      <!-- USER PAGES -->
      <template v-else>
        <UserDashboard
          v-if="activePage === 'dashboard'"
          :theme="theme"
          :user="user"
          :today-label="todayLabel"
          :summary="summary"
          :user-stats="userStats"
          :my-requests="myRequests"
          :all-products="allProducts"
          @go-page="goPage"
          @open-requests-filter="openRequestsWithFilter"
          @open-request-detail="(r) => selectedRequest = r"
          @open-product-detail="openProductDetail"
        />
        <UserCatalog
          v-else-if="activePage === 'catalog'"
          :products="products"
          :product-meta="productMeta"
          :loading-products="loadingProducts"
          :categories="categories"
          :filters="inventoryFilters"
          v-model:view-mode="catalogViewMode"
          @fetch-products="fetchProducts"
          @open-product-detail="openProductDetail"
        />
        <UserRequests
          v-else-if="activePage === 'requests'"
          :requests="filteredMyRequests"
          v-model:search="requestSearch"
          v-model:status-filter="requestFilter"
          @go-catalog="goPage('catalog')"
          @open-detail="(r) => selectedRequest = r"
          @cancel-request="cancelPendingRequest"
        />
        <UserHistory
          v-else-if="activePage === 'history'"
          :transactions="filteredMyTransactions"
          :tx-filters="txFilters"
          @open-detail="(tx) => selectedTx = tx"
        />
      </template>
    </main>
  </div>

  <!-- SHARED PROFILE MODAL -->
  <ProfileModal
    :show="showProfileModal"
    :user="user"
    :is-admin="isAdmin"
    @close="showProfileModal = false"
    @save-profile="handleSaveProfile"
    @request-logout="showLogoutConfirm = true"
    @toast="(msg, type) => showToast(msg, type)"
  />

  <!-- PRODUCT MODAL (ADMIN) -->
  <div v-if="showProductModal" class="modal-backdrop" @click.self="showProductModal = false">
    <div class="modal-card">
      <div class="modal-head">
        <h3>{{ editingProductId ? 'Edit Product' : 'Add Product' }}</h3>
        <button class="icon-btn" @click="showProductModal = false"><X :size="15" /></button>
      </div>
      <form @submit.prevent="saveProduct" class="form-stack">
        <div class="field">
          <label>Category</label>
          <select v-model="productForm.category_id" class="select" required>
            <option v-for="c in categories" :key="c.id" :value="c.id">{{ c.name }}</option>
          </select>
        </div>
        <div class="field">
          <label>Product Name</label>
          <input v-model="productForm.name" class="input" placeholder="Contoh: TP-Link Archer AX23 Wi-Fi 6" required />
        </div>
        <div class="form-row">
          <div class="field"><label>Stock</label><input v-model.number="productForm.stock" type="number" min="0" class="input" required /></div>
          <div class="field"><label>Price (IDR)</label><input v-model.number="productForm.price" type="number" min="1" class="input" placeholder="Contoh: 1500000" required /></div>
        </div>
        <p v-if="productError" class="error-banner">{{ productError }}</p>
        <div class="modal-actions">
          <button type="button" class="btn-secondary" @click="showProductModal = false">Cancel</button>
          <button type="submit" class="btn-primary" :disabled="productSaving">{{ productSaving ? 'Saving...' : 'Save' }}</button>
        </div>
      </form>
    </div>
  </div>

  <!-- CATEGORY MODAL (ADMIN) -->
  <div v-if="showCategoryModal" class="modal-backdrop" @click.self="showCategoryModal = false">
    <div class="modal-card">
      <div class="modal-head">
        <h3>{{ editingCategoryId ? 'Edit Category' : 'Add Category' }}</h3>
        <button class="icon-btn" @click="showCategoryModal = false"><X :size="15" /></button>
      </div>
      <form @submit.prevent="saveCategory" class="form-stack">
        <div class="field"><label>Code</label><input v-model="categoryForm.code" class="input" required /></div>
        <div class="field"><label>Name</label><input v-model="categoryForm.name" class="input" required /></div>
        <div class="field"><label>Description</label><input v-model="categoryForm.description" class="input" /></div>
        <div class="modal-actions">
          <button type="button" class="btn-secondary" @click="showCategoryModal = false">Cancel</button>
          <button type="submit" class="btn-primary">Save</button>
        </div>
      </form>
    </div>
  </div>

  <!-- RECORD / EDIT TRANSACTION MODAL (ADMIN) -->
  <div v-if="showTxModal" class="modal-backdrop" @click.self="showTxModal = false">
    <div class="modal-card">
      <div class="modal-head">
        <h3>{{ editingTxId ? 'Edit Stock Transaction' : 'Record Stock Transaction' }}</h3>
        <button class="icon-btn" @click="showTxModal = false"><X :size="15" /></button>
      </div>
      <form @submit.prevent="saveTransaction" class="form-stack">
        <div class="field">
          <label>Product</label>
          <select v-model.number="txForm.product_id" class="select" required>
            <option v-for="p in allProducts" :key="p.id" :value="p.id">{{ p.sku }} — {{ p.name }} (Stock: {{ p.stock }})</option>
          </select>
        </div>
        <div class="form-row">
          <div class="field"><label>Type</label><select v-model="txForm.type" class="select"><option value="IN">Stock In</option><option value="OUT">Stock Out</option></select></div>
          <div class="field"><label>Quantity</label><input v-model.number="txForm.quantity" type="number" min="1" class="input" required /></div>
        </div>
        <div class="field"><label>Note</label><input v-model="txForm.note" class="input" placeholder="Restock PO / order note" /></div>
        <p v-if="txError" class="error-banner">{{ txError }}</p>
        <div class="modal-actions">
          <button type="button" class="btn-secondary" @click="showTxModal = false">Cancel</button>
          <button type="submit" class="btn-primary" :disabled="txSaving">{{ txSaving ? 'Saving...' : 'Save Transaction' }}</button>
        </div>
      </form>
    </div>
  </div>

  <!-- ADMIN REQUEST DETAILS MODAL -->
  <div v-if="selectedAdminRequest" class="modal-backdrop" @click.self="selectedAdminRequest = null">
    <div class="modal-card">
      <div class="modal-head">
        <h3>Request Details — {{ selectedAdminRequest.id }}</h3>
        <button class="icon-btn" @click="selectedAdminRequest = null"><X :size="15" /></button>
      </div>
      <div class="detail-grid" style="margin-bottom:14px">
        <div class="detail-item"><span>Requester</span><strong>{{ selectedAdminRequest.user }}</strong></div>
        <div class="detail-item"><span>Submission Date</span><strong>{{ formatDate(selectedAdminRequest.date) }}</strong></div>
        <div class="detail-item"><span>Product Name</span><strong>{{ selectedAdminRequest.product_name }}</strong></div>
        <div class="detail-item"><span>SKU</span><strong>{{ selectedAdminRequest.sku }}</strong></div>
        <div class="detail-item"><span>Available Stock</span><strong>{{ getAvailableStockForRequest(selectedAdminRequest) }}</strong></div>
        <div class="detail-item"><span>Requested Qty</span><strong>{{ selectedAdminRequest.quantity }}</strong></div>
        <div class="detail-item"><span>Current Status</span><span class="badge" :class="reqBadge(selectedAdminRequest.status)">{{ selectedAdminRequest.status }}</span></div>
        <div class="detail-item"><span>User Notes</span><strong>{{ selectedAdminRequest.note || '-' }}</strong></div>
      </div>
      <div v-if="selectedAdminRequest.rejection_reason" class="error-banner" style="margin-bottom:12px">
        Rejection Reason: {{ selectedAdminRequest.rejection_reason }}
      </div>
      <div v-if="showRejectBox && selectedAdminRequest.status === 'Pending'" class="field" style="margin-bottom:12px">
        <label>Rejection Reason (Required)</label>
        <input v-model="rejectReason" class="input" placeholder="Explain why this request is rejected..." />
      </div>
      <p v-if="adminReqError" class="error-banner" style="margin-bottom:12px">{{ adminReqError }}</p>
      <div v-if="selectedAdminRequest.history?.length" style="margin-bottom:16px">
        <h4 style="font-size:12px; color:var(--text-secondary); margin:0 0 8px">Status History</h4>
        <div v-for="(h, idx) in selectedAdminRequest.history" :key="idx" style="font-size:12px; padding:6px 0; border-bottom:1px solid var(--border-color)">
          <strong>{{ h.status }}</strong> · <span class="text-muted">{{ formatDate(h.date) }}</span>
          <p class="text-muted" style="margin:2px 0 0">{{ h.note }}</p>
        </div>
      </div>
      <div class="modal-actions">
        <template v-if="selectedAdminRequest.status === 'Pending'">
          <button v-if="!showRejectBox" type="button" class="btn-danger" @click="showRejectBox = true">Reject Request</button>
          <button v-else type="button" class="btn-danger" @click="confirmRejectAdminRequest(selectedAdminRequest)">Confirm Reject</button>
          <button type="button" class="btn-primary" @click="approveAdminRequest(selectedAdminRequest)">Approve Request</button>
        </template>
        <template v-else-if="selectedAdminRequest.status === 'Approved'">
          <button type="button" class="btn-primary" :disabled="adminReqLoading" @click="fulfillAdminRequest(selectedAdminRequest)">
            {{ adminReqLoading ? 'Processing...' : 'Fulfill & Record Stock Out' }}
          </button>
        </template>
        <button type="button" class="btn-secondary" @click="selectedAdminRequest = null">Close</button>
      </div>
    </div>
  </div>

  <!-- USER PRODUCT DETAILS & REQUEST MODAL -->
  <div v-if="selectedProduct" class="modal-backdrop" @click.self="selectedProduct = null">
    <div class="modal-card">
      <div class="modal-head">
        <h3>Product Details & Request</h3>
        <button class="icon-btn" @click="selectedProduct = null"><X :size="15" /></button>
      </div>
      <div class="detail-grid" style="margin-bottom:14px">
        <div class="detail-item"><span>Product Name</span><strong>{{ selectedProduct.name }}</strong></div>
        <div class="detail-item"><span>SKU</span><strong>{{ selectedProduct.sku }}</strong></div>
        <div class="detail-item"><span>Category</span><strong>{{ selectedProduct.category?.name || '-' }}</strong></div>
        <div class="detail-item"><span>Available Stock</span><strong>{{ selectedProduct.stock }}</strong></div>
        <div class="detail-item"><span>Status</span><span class="badge" :class="stockBadge(selectedProduct.stock).cls">{{ stockBadge(selectedProduct.stock).label }}</span></div>
      </div>
      <form @submit.prevent="submitProductRequest" class="form-stack">
        <div class="field">
          <label>Requested Quantity</label>
          <input v-model.number="requestQty" type="number" min="1" :max="Math.max(selectedProduct.stock, 1)" class="input" :disabled="selectedProduct.stock === 0" required />
        </div>
        <div class="field">
          <label>Request Notes (Optional)</label>
          <input v-model="requestNote" class="input" placeholder="e.g., Needed for office setup" :disabled="selectedProduct.stock === 0" />
        </div>
        <p v-if="requestError" class="error-banner">{{ requestError }}</p>
        <div class="modal-actions">
          <button type="button" class="btn-secondary" @click="selectedProduct = null">Close</button>
          <button type="submit" class="btn-primary" :disabled="selectedProduct.stock === 0">Submit Request</button>
        </div>
      </form>
    </div>
  </div>

  <!-- USER REQUEST DETAILS MODAL -->
  <div v-if="selectedRequest" class="modal-backdrop" @click.self="selectedRequest = null">
    <div class="modal-card">
      <div class="modal-head">
        <h3>Request Details — {{ selectedRequest.id }}</h3>
        <button class="icon-btn" @click="selectedRequest = null"><X :size="15" /></button>
      </div>
      <div class="detail-grid" style="margin-bottom:14px">
        <div class="detail-item"><span>Product</span><strong>{{ selectedRequest.product_name }}</strong></div>
        <div class="detail-item"><span>SKU</span><strong>{{ selectedRequest.sku }}</strong></div>
        <div class="detail-item"><span>Quantity</span><strong>{{ selectedRequest.quantity }}</strong></div>
        <div class="detail-item"><span>Date</span><strong>{{ formatDate(selectedRequest.date) }}</strong></div>
        <div class="detail-item"><span>Status</span><span class="badge" :class="reqBadge(selectedRequest.status)">{{ selectedRequest.status }}</span></div>
        <div v-if="selectedRequest.note" class="detail-item"><span>Notes</span><strong>{{ selectedRequest.note }}</strong></div>
      </div>
      <div v-if="selectedRequest.rejection_reason" class="error-banner" style="margin-bottom:12px">
        Rejection Reason: {{ selectedRequest.rejection_reason }}
      </div>
      <div v-if="selectedRequest.history?.length" style="margin-bottom:16px">
        <h4 style="font-size:12px; color:var(--text-secondary); margin:0 0 8px">Status History</h4>
        <div v-for="(h, idx) in selectedRequest.history" :key="idx" style="font-size:12px; padding:6px 0; border-bottom:1px solid var(--border-color)">
          <strong>{{ h.status }}</strong> · <span class="text-muted">{{ formatDate(h.date) }}</span>
          <p class="text-muted" style="margin:2px 0 0">{{ h.note }}</p>
        </div>
      </div>
      <div class="modal-actions">
        <button v-if="selectedRequest.status === 'Pending'" type="button" class="btn-danger" @click="cancelPendingRequest(selectedRequest)">Cancel Request</button>
        <button type="button" class="btn-secondary" @click="selectedRequest = null">Close</button>
      </div>
    </div>
  </div>

  <!-- USER TRANSACTION DETAILS MODAL -->
  <div v-if="selectedTx" class="modal-backdrop" @click.self="selectedTx = null">
    <div class="modal-card">
      <div class="modal-head">
        <h3>Transaction Details</h3>
        <button class="icon-btn" @click="selectedTx = null"><X :size="15" /></button>
      </div>
      <div class="detail-grid" style="margin-bottom:16px">
        <div class="detail-item"><span>Transaction ID</span><strong>TRX-{{ String(selectedTx.id).padStart(4, '0') }}</strong></div>
        <div class="detail-item"><span>Product</span><strong>{{ selectedTx.product_name }}</strong></div>
        <div class="detail-item"><span>SKU</span><strong>{{ selectedTx.product_sku }}</strong></div>
        <div class="detail-item"><span>Type</span><span class="badge" :class="selectedTx.type === 'IN' ? 'success' : 'info'">{{ selectedTx.type === 'IN' ? 'Stock In' : 'Stock Out' }}</span></div>
        <div class="detail-item"><span>Quantity</span><strong>{{ selectedTx.quantity }}</strong></div>
        <div class="detail-item"><span>Date</span><strong>{{ formatDate(selectedTx.created_at) }}</strong></div>
        <div class="detail-item"><span>Note</span><strong>{{ selectedTx.note || '-' }}</strong></div>
      </div>
      <div class="modal-actions">
        <button type="button" class="btn-secondary" @click="selectedTx = null">Close</button>
      </div>
    </div>
  </div>

  <!-- LOGOUT CONFIRMATION -->
  <div v-if="showLogoutConfirm" class="modal-backdrop" @click.self="showLogoutConfirm = false">
    <div class="modal-card" style="max-width: 380px">
      <div class="modal-head"><h3>Confirm Logout</h3><button class="icon-btn" @click="showLogoutConfirm = false"><X :size="15" /></button></div>
      <p class="page-subtitle" style="margin-bottom: 18px">Are you sure you want to end your current session?</p>
      <div class="modal-actions">
        <button class="btn-secondary" @click="showLogoutConfirm = false">Cancel</button>
        <button class="btn-danger" @click="confirmLogout">Logout</button>
      </div>
    </div>
  </div>
</template>