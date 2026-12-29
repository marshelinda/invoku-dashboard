<script setup>
import { ref, computed, onMounted, onUnmounted } from 'vue'
import api from './services/api'

// Auth State
const token = ref(localStorage.getItem('invoku_token') || '')
const user = ref(JSON.parse(localStorage.getItem('invoku_user') || 'null'))
const isAuthenticated = computed(() => Boolean(token.value && user.value))
const isAdmin = computed(() => user.value?.role === 'admin')

// Login Form
const loginForm = ref({ email: '', password: '' })
const loginLoading = ref(false)
const loginError = ref('')

// Navigation
const activeTab = ref('dashboard') // dashboard | products | transactions

// Dashboard Data
const summary = ref({
  stats: {
    total_products: 0,
    total_categories: 0,
    total_stock: 0,
    total_asset_value: 0,
    low_stock_count: 0,
    total_transactions: 0,
  },
  recent_transactions: [],
  low_stock_items: [],
})

// Categories & Products
const categories = ref([])
const products = ref([])
const productMeta = ref({ total: 0, page: 1, limit: 15, total_pages: 1 })
const productFilters = ref({ search: '', category_id: '', low_stock_only: false })
const loadingProducts = ref(false)

// Transactions
const transactions = ref([])
const txMeta = ref({ total: 0, page: 1, limit: 15, total_pages: 1 })
const txFilterType = ref('')

// Modal Product (Admin)
const showProductModal = ref(false)
const editingProductId = ref(null)
const productForm = ref({
  sku: '',
  name: '',
  category_id: '',
  stock: 0,
  min_stock: 5,
  price: 0,
  unit: 'Unit',
  location: '',
})

// Modal Transaction (IN/OUT)
const showTxModal = ref(false)
const txForm = ref({
  product_id: '',
  type: 'IN',
  quantity: 1,
  note: '',
})

const toast = ref({ show: false, message: '', type: 'success' })

function showToast(message, type = 'success') {
  toast.value = { show: true, message, type }
  setTimeout(() => {
    toast.value.show = false
  }, 3000)
}

function formatRupiah(num) {
  return new Intl.NumberFormat('id-ID', {
    style: 'currency',
    currency: 'IDR',
    maximumFractionDigits: 0,
  }).format(num || 0)
}

function formatDate(iso) {
  if (!iso) return '-'
  return new Date(iso).toLocaleString('id-ID', {
    day: '2-digit',
    month: 'short',
    year: 'numeric',
    hour: '2-digit',
    minute: '2-digit',
  })
}

// Auth Actions
async function handleLogin() {
  loginError.value = ''
  loginLoading.value = true
  try {
    const { data } = await api.post('/api/auth/login', loginForm.value)
    token.value = data.access_token
    user.value = data.user
    localStorage.setItem('invoku_token', data.access_token)
    localStorage.setItem('invoku_user', JSON.stringify(data.user))
    loginForm.value = { email: '', password: '' }
    await loadAllData()
  } catch (err) {
    loginError.value = err.response?.data?.detail || 'Login gagal. Periksa kembali email dan password.'
  } finally {
    loginLoading.value = false
  }
}

function fillDemo(role) {
  if (role === 'admin') {
    loginForm.value = { email: 'admin@invoku.id', password: 'admin123' }
  } else {
    loginForm.value = { email: 'staff@invoku.id', password: 'staff123' }
  }
}

function handleLogout() {
  token.value = ''
  user.value = null
  localStorage.removeItem('invoku_token')
  localStorage.removeItem('invoku_user')
}

// Fetchers
async function fetchDashboard() {
  const { data } = await api.get('/api/dashboard/summary')
  summary.value = data
}

async function fetchCategories() {
  const { data } = await api.get('/api/categories/')
  categories.value = data
}

async function fetchProducts(page = 1) {
  loadingProducts.value = true
  try {
    const params = {
      page,
      limit: productMeta.value.limit,
      low_stock_only: productFilters.value.low_stock_only,
    }
    if (productFilters.value.search.trim()) params.search = productFilters.value.search.trim()
    if (productFilters.value.category_id) params.category_id = productFilters.value.category_id

    const { data } = await api.get('/api/products/', { params })
    products.value = data.items
    productMeta.value = {
      total: data.total,
      page: data.page,
      limit: data.limit,
      total_pages: data.total_pages,
    }
  } finally {
    loadingProducts.value = false
  }
}

async function fetchTransactions(page = 1) {
  const params = { page, limit: txMeta.value.limit }
  if (txFilterType.value) params.type = txFilterType.value

  const { data } = await api.get('/api/transactions/', { params })
  transactions.value = data.items
  txMeta.value = {
    total: data.total,
    page: data.page,
    limit: data.limit,
    total_pages: data.total_pages,
  }
}

async function loadAllData() {
  await Promise.all([fetchDashboard(), fetchCategories(), fetchProducts(1), fetchTransactions(1)])
}

// Product CRUD (Admin)
function openCreateProduct() {
  editingProductId.value = null
  productForm.value = {
    sku: '',
    name: '',
    category_id: categories.value[0]?.id || '',
    stock: 0,
    min_stock: 5,
    price: 0,
    unit: 'Unit',
    location: '',
  }
  showProductModal.value = true
}

function openEditProduct(p) {
  editingProductId.value = p.id
  productForm.value = {
    sku: p.sku,
    name: p.name,
    category_id: p.category_id,
    stock: p.stock,
    min_stock: p.min_stock,
    price: Number(p.price),
    unit: p.unit,
    location: p.location || '',
  }
  showProductModal.value = true
}

async function saveProduct() {
  try {
    if (editingProductId.value) {
      await api.put(`/api/products/${editingProductId.value}`, productForm.value)
      showToast('Produk berhasil diperbarui.')
    } else {
      await api.post('/api/products/', productForm.value)
      showToast('Produk baru berhasil ditambahkan.')
    }
    showProductModal.value = false
    await Promise.all([fetchProducts(productMeta.value.page), fetchDashboard()])
  } catch (err) {
    showToast(err.response?.data?.detail || 'Gagal menyimpan produk.', 'error')
  }
}

async function deleteProduct(p) {
  if (!confirm(`Hapus produk "${p.name}" (${p.sku})?`)) return
  try {
    await api.delete(`/api/products/${p.id}`)
    showToast('Produk berhasil dihapus.')
    await Promise.all([fetchProducts(productMeta.value.page), fetchDashboard()])
  } catch (err) {
    showToast(err.response?.data?.detail || 'Gagal menghapus produk.', 'error')
  }
}

// Transaction Actions
function openTxModal(product = null) {
  txForm.value = {
    product_id: product?.id || products.value[0]?.id || '',
    type: 'IN',
    quantity: 1,
    note: '',
  }
  showTxModal.value = true
}

async function saveTransaction() {
  try {
    await api.post('/api/transactions/', txForm.value)
    showToast('Transaksi stok berhasil dicatat.')
    showTxModal.value = false
    await Promise.all([
      fetchDashboard(),
      fetchProducts(productMeta.value.page),
      fetchTransactions(1),
    ])
  } catch (err) {
    showToast(err.response?.data?.detail || 'Gagal mencatat transaksi.', 'error')
  }
}

const onUnauthorized = () => handleLogout()

onMounted(async () => {
  window.addEventListener('invoku:unauthorized', onUnauthorized)
  if (isAuthenticated.value) {
    await loadAllData()
  }
})

onUnmounted(() => {
  window.removeEventListener('invoku:unauthorized', onUnauthorized)
})
</script>

<template>
  <!-- Toast Notification -->
  <div
    v-if="toast.show"
    class="fixed bottom-5 right-5 z-50 px-4 py-3 rounded-lg text-white text-sm font-medium shadow-lg"
    :style="{ backgroundColor: toast.type === 'error' ? '#dc2626' : '#059669' }"
  >
    {{ toast.message }}
  </div>

  <!-- LOGIN VIEW -->
  <div v-if="!isAuthenticated" class="invoku-login-bg">
    <div class="invoku-login-card">
      <div class="invoku-brand">
        <span class="invoku-logo-badge">IV</span>
        <div>
          <h1>INVOKU</h1>
          <p>Smart Inventory. Smarter Technology Management.</p>
        </div>
      </div>

      <form @submit.prevent="handleLogin" class="invoku-form">
        <label>
          <span>Email</span>
          <input v-model="loginForm.email" type="email" required placeholder="admin@invoku.id" />
        </label>
        <label>
          <span>Password</span>
          <input v-model="loginForm.password" type="password" required placeholder="••••••••" />
        </label>

        <p v-if="loginError" class="invoku-error">{{ loginError }}</p>

        <button type="submit" class="invoku-btn-primary" :disabled="loginLoading">
          {{ loginLoading ? 'Memproses...' : 'Masuk ke Dashboard' }}
        </button>
      </form>

      <div class="invoku-demo-box">
        <span>Akun Demo:</span>
        <button type="button" @click="fillDemo('admin')">Admin</button>
        <button type="button" @click="fillDemo('staff')">Staff</button>
      </div>
    </div>
  </div>

  <!-- MAIN DASHBOARD -->
  <div v-else class="invoku-shell">
    <!-- Sidebar -->
    <aside class="invoku-sidebar">
      <div class="invoku-brand small">
        <span class="invoku-logo-badge">IV</span>
        <div>
          <h2>INVOKU</h2>
          <p>Inventory System</p>
        </div>
      </div>

      <nav class="invoku-nav">
        <button :class="{ active: activeTab === 'dashboard' }" @click="activeTab = 'dashboard'; fetchDashboard()">
          Dashboard
        </button>
        <button :class="{ active: activeTab === 'products' }" @click="activeTab = 'products'; fetchProducts(1)">
          Data Produk
        </button>
        <button :class="{ active: activeTab === 'transactions' }" @click="activeTab = 'transactions'; fetchTransactions(1)">
          Transaksi Stok
        </button>
      </nav>

      <div class="invoku-user-box">
        <div>
          <strong>{{ user.username }}</strong>
          <span class="invoku-role-badge" :class="user.role">{{ user.role.toUpperCase() }}</span>
        </div>
        <button class="invoku-btn-logout" @click="handleLogout">Keluar</button>
      </div>
    </aside>

    <!-- Content -->
    <main class="invoku-main">
      <!-- DASHBOARD TAB -->
      <section v-if="activeTab === 'dashboard'">
        <header class="invoku-header">
          <div>
            <h1>Ringkasan Inventaris</h1>
            <p>Pantau stok, nilai aset, dan pergerakan barang secara real-time.</p>
          </div>
          <button class="invoku-btn-primary" @click="openTxModal()">+ Catat Transaksi</button>
        </header>

        <div class="invoku-stats-grid">
          <div class="invoku-stat-card">
            <span>Total Produk (SKU)</span>
            <strong>{{ summary.stats.total_products.toLocaleString('id-ID') }}</strong>
          </div>
          <div class="invoku-stat-card">
            <span>Total Kategori</span>
            <strong>{{ summary.stats.total_categories }}</strong>
          </div>
          <div class="invoku-stat-card">
            <span>Total Unit Stok</span>
            <strong>{{ summary.stats.total_stock.toLocaleString('id-ID') }}</strong>
          </div>
          <div class="invoku-stat-card accent">
            <span>Total Nilai Aset</span>
            <strong>{{ formatRupiah(summary.stats.total_asset_value) }}</strong>
          </div>
          <div class="invoku-stat-card warn">
            <span>Stok Menipis / Kritis</span>
            <strong>{{ summary.stats.low_stock_count }}</strong>
          </div>
          <div class="invoku-stat-card">
            <span>Total Transaksi</span>
            <strong>{{ summary.stats.total_transactions }}</strong>
          </div>
        </div>

        <div class="invoku-two-col">
          <div class="invoku-panel">
            <h3>Peringatan Stok Menipis</h3>
            <table class="invoku-table">
              <thead>
                <tr>
                  <th>SKU</th>
                  <th>Produk</th>
                  <th>Stok</th>
                  <th>Min</th>
                </tr>
              </thead>
              <tbody>
                <tr v-for="item in summary.low_stock_items" :key="item.id">
                  <td><code>{{ item.sku }}</code></td>
                  <td>{{ item.name }}</td>
                  <td class="text-danger"><strong>{{ item.stock }}</strong></td>
                  <td>{{ item.min_stock }}</td>
                </tr>
              </tbody>
            </table>
          </div>

          <div class="invoku-panel">
            <h3>Transaksi Terbaru</h3>
            <table class="invoku-table">
              <thead>
                <tr>
                  <th>Tipe</th>
                  <th>Produk</th>
                  <th>Qty</th>
                  <th>Oleh</th>
                </tr>
              </thead>
              <tbody>
                <tr v-for="tx in summary.recent_transactions" :key="tx.id">
                  <td>
                    <span class="invoku-badge" :class="tx.type === 'IN' ? 'in' : 'out'">
                      {{ tx.type }}
                    </span>
                  </td>
                  <td>{{ tx.product_name }}</td>
                  <td><strong>{{ tx.quantity }}</strong></td>
                  <td>{{ tx.username }}</td>
                </tr>
              </tbody>
            </table>
          </div>
        </div>
      </section>

      <!-- PRODUCTS TAB -->
      <section v-if="activeTab === 'products'">
        <header class="invoku-header">
          <div>
            <h1>Data Produk ({{ productMeta.total.toLocaleString('id-ID') }} item)</h1>
            <p>Pencarian cepat, filter kategori, dan pengelolaan stok gudang.</p>
          </div>
          <button v-if="isAdmin" class="invoku-btn-primary" @click="openCreateProduct">+ Tambah Produk</button>
        </header>

        <div class="invoku-toolbar">
          <input
            v-model="productFilters.search"
            @keyup.enter="fetchProducts(1)"
            placeholder="Cari nama produk, SKU, atau lokasi rak..."
          />
          <select v-model="productFilters.category_id" @change="fetchProducts(1)">
            <option value="">Semua Kategori</option>
            <option v-for="cat in categories" :key="cat.id" :value="cat.id">
              {{ cat.code }} — {{ cat.name }}
            </option>
          </select>
          <label class="invoku-check">
            <input type="checkbox" v-model="productFilters.low_stock_only" @change="fetchProducts(1)" />
            Stok menipis saja
          </label>
          <button class="invoku-btn-secondary" @click="fetchProducts(1)">Filter</button>
        </div>

        <div class="invoku-panel">
          <p v-if="loadingProducts">Memuat data...</p>
          <table v-else class="invoku-table">
            <thead>
              <tr>
                <th>SKU</th>
                <th>Nama Produk</th>
                <th>Kategori</th>
                <th>Stok</th>
                <th>Harga</th>
                <th>Lokasi</th>
                <th>Aksi</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="p in products" :key="p.id">
                <td><code>{{ p.sku }}</code></td>
                <td>{{ p.name }}</td>
                <td>{{ p.category?.name || '-' }}</td>
                <td>
                  <span :class="p.stock <= p.min_stock ? 'text-danger' : 'text-ok'">
                    <strong>{{ p.stock }}</strong> {{ p.unit }}
                  </span>
                </td>
                <td>{{ formatRupiah(p.price) }}</td>
                <td>{{ p.location || '-' }}</td>
                <td class="invoku-actions">
                  <button @click="openTxModal(p)">IN/OUT</button>
                  <button v-if="isAdmin" @click="openEditProduct(p)">Edit</button>
                  <button v-if="isAdmin" class="danger" @click="deleteProduct(p)">Hapus</button>
                </td>
              </tr>
            </tbody>
          </table>

          <div class="invoku-pagination">
            <span>Halaman {{ productMeta.page }} dari {{ productMeta.total_pages }}</span>
            <div>
              <button :disabled="productMeta.page <= 1" @click="fetchProducts(productMeta.page - 1)">Sebelumnya</button>
              <button :disabled="productMeta.page >= productMeta.total_pages" @click="fetchProducts(productMeta.page + 1)">Berikutnya</button>
            </div>
          </div>
        </div>
      </section>

      <!-- TRANSACTIONS TAB -->
      <section v-if="activeTab === 'transactions'">
        <header class="invoku-header">
          <div>
            <h1>Riwayat Transaksi ({{ txMeta.total }})</h1>
            <p>Log pergerakan barang masuk (IN) dan barang keluar (OUT).</p>
          </div>
          <button class="invoku-btn-primary" @click="openTxModal()">+ Catat Transaksi</button>
        </header>

        <div class="invoku-toolbar">
          <select v-model="txFilterType" @change="fetchTransactions(1)">
            <option value="">Semua Tipe</option>
            <option value="IN">Barang Masuk (IN)</option>
            <option value="OUT">Barang Keluar (OUT)</option>
          </select>
        </div>

        <div class="invoku-panel">
          <table class="invoku-table">
            <thead>
              <tr>
                <th>Waktu</th>
                <th>Tipe</th>
                <th>SKU</th>
                <th>Produk</th>
                <th>Qty</th>
                <th>Catatan</th>
                <th>Petugas</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="tx in transactions" :key="tx.id">
                <td>{{ formatDate(tx.created_at) }}</td>
                <td>
                  <span class="invoku-badge" :class="tx.type === 'IN' ? 'in' : 'out'">
                    {{ tx.type }}
                  </span>
                </td>
                <td><code>{{ tx.product_sku }}</code></td>
                <td>{{ tx.product_name }}</td>
                <td><strong>{{ tx.quantity }}</strong></td>
                <td>{{ tx.note || '-' }}</td>
                <td>{{ tx.username }}</td>
              </tr>
            </tbody>
          </table>

          <div class="invoku-pagination">
            <span>Halaman {{ txMeta.page }} dari {{ txMeta.total_pages }}</span>
            <div>
              <button :disabled="txMeta.page <= 1" @click="fetchTransactions(txMeta.page - 1)">Sebelumnya</button>
              <button :disabled="txMeta.page >= txMeta.total_pages" @click="fetchTransactions(txMeta.page + 1)">Berikutnya</button>
            </div>
          </div>
        </div>
      </section>
    </main>
  </div>

  <!-- MODAL PRODUK (ADMIN) -->
  <div v-if="showProductModal" class="invoku-modal-overlay" @click.self="showProductModal = false">
    <div class="invoku-modal">
      <h3>{{ editingProductId ? 'Edit Produk' : 'Tambah Produk Baru' }}</h3>
      <form @submit.prevent="saveProduct" class="invoku-form">
        <div class="invoku-form-row">
          <label><span>SKU</span><input v-model="productForm.sku" required /></label>
          <label>
            <span>Kategori</span>
            <select v-model="productForm.category_id" required>
              <option v-for="cat in categories" :key="cat.id" :value="cat.id">{{ cat.name }}</option>
            </select>
          </label>
        </div>
        <label><span>Nama Produk</span><input v-model="productForm.name" required /></label>
        <div class="invoku-form-row">
          <label><span>Stok</span><input v-model.number="productForm.stock" type="number" min="0" required /></label>
          <label><span>Min Stok</span><input v-model.number="productForm.min_stock" type="number" min="0" required /></label>
        </div>
        <div class="invoku-form-row">
          <label><span>Harga (Rp)</span><input v-model.number="productForm.price" type="number" min="1" required /></label>
          <label><span>Satuan</span><input v-model="productForm.unit" required /></label>
        </div>
        <label><span>Lokasi Rak</span><input v-model="productForm.location" placeholder="Contoh: Rak A1-02" /></label>

        <div class="invoku-modal-actions">
          <button type="button" class="invoku-btn-secondary" @click="showProductModal = false">Batal</button>
          <button type="submit" class="invoku-btn-primary">Simpan</button>
        </div>
      </form>
    </div>
  </div>

  <!-- MODAL TRANSAKSI -->
  <div v-if="showTxModal" class="invoku-modal-overlay" @click.self="showTxModal = false">
    <div class="invoku-modal">
      <h3>Catat Transaksi Stok</h3>
      <form @submit.prevent="saveTransaction" class="invoku-form">
        <label>
          <span>Produk</span>
          <select v-model.number="txForm.product_id" required>
            <option v-for="p in products" :key="p.id" :value="p.id">
              {{ p.sku }} — {{ p.name }} (Stok: {{ p.stock }})
            </option>
          </select>
        </label>
        <div class="invoku-form-row">
          <label>
            <span>Tipe</span>
            <select v-model="txForm.type" required>
              <option value="IN">Barang Masuk (IN)</option>
              <option value="OUT">Barang Keluar (OUT)</option>
            </select>
          </label>
          <label>
            <span>Jumlah (Qty)</span>
            <input v-model.number="txForm.quantity" type="number" min="1" required />
          </label>
        </div>
        <label><span>Catatan</span><input v-model="txForm.note" placeholder="Contoh: Restock supplier / permintaan divisi" /></label>

        <div class="invoku-modal-actions">
          <button type="button" class="invoku-btn-secondary" @click="showTxModal = false">Batal</button>
          <button type="submit" class="invoku-btn-primary">Simpan Transaksi</button>
        </div>
      </form>
    </div>
  </div>
</template>

<style scoped>
* { box-sizing: border-box; }
.invoku-login-bg { min-height: 100vh; display: flex; align-items: center; justify-content: center; background: #0f172a; padding: 24px; font-family: system-ui, -apple-system, sans-serif; }
.invoku-login-card { width: 100%; max-width: 420px; background: #fff; border-radius: 16px; padding: 32px; box-shadow: 0 20px 40px rgba(0,0,0,0.3); }
.invoku-brand { display: flex; align-items: center; gap: 12px; margin-bottom: 24px; }
.invoku-brand h1, .invoku-brand h2 { margin: 0; font-size: 22px; color: #0f172a; }
.invoku-brand p { margin: 2px 0 0; font-size: 12px; color: #64748b; }
.invoku-logo-badge { width: 42px; height: 42px; border-radius: 10px; background: linear-gradient(135deg, #2563eb, #0ea5e9); color: #fff; font-weight: 800; display: grid; place-items: center; }
.invoku-shell { display: flex; min-height: 100vh; background: #f1f5f9; font-family: system-ui, -apple-system, sans-serif; color: #0f172a; }
.invoku-sidebar { width: 250px; background: #0f172a; color: #fff; display: flex; flex-direction: column; padding: 24px 18px; }
.invoku-sidebar .invoku-brand h2 { color: #fff; font-size: 18px; }
.invoku-sidebar .invoku-brand p { color: #94a3b8; }
.invoku-nav { display: flex; flex-direction: column; gap: 8px; flex: 1; margin-top: 12px; }
.invoku-nav button { text-align: left; background: transparent; border: none; color: #cbd5e1; padding: 10px 14px; border-radius: 8px; cursor: pointer; font-weight: 500; }
.invoku-nav button.active, .invoku-nav button:hover { background: #1e293b; color: #fff; }
.invoku-user-box { border-top: 1px solid #1e293b; padding-top: 16px; display: flex; justify-content: space-between; align-items: center; }
.invoku-role-badge { display: inline-block; margin-left: 6px; font-size: 10px; padding: 2px 6px; border-radius: 99px; background: #334155; }
.invoku-role-badge.admin { background: #2563eb; }
.invoku-btn-logout { background: transparent; border: 1px solid #475569; color: #e2e8f0; padding: 6px 10px; border-radius: 6px; cursor: pointer; font-size: 12px; }
.invoku-main { flex: 1; padding: 28px; overflow-x: auto; }
.invoku-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 20px; }
.invoku-header h1 { margin: 0; font-size: 24px; }
.invoku-header p { margin: 4px 0 0; color: #64748b; font-size: 14px; }
.invoku-stats-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(180px, 1fr)); gap: 16px; margin-bottom: 20px; }
.invoku-stat-card { background: #fff; border-radius: 12px; padding: 18px; box-shadow: 0 1px 3px rgba(0,0,0,0.06); }
.invoku-stat-card span { display: block; font-size: 12px; color: #64748b; margin-bottom: 6px; }
.invoku-stat-card strong { font-size: 20px; }
.invoku-stat-card.accent strong { color: #2563eb; }
.invoku-stat-card.warn strong { color: #dc2626; }
.invoku-two-col { display: grid; grid-template-columns: 1fr 1fr; gap: 16px; }
.invoku-panel { background: #fff; border-radius: 12px; padding: 18px; box-shadow: 0 1px 3px rgba(0,0,0,0.06); }
.invoku-panel h3 { margin: 0 0 12px; font-size: 16px; }
.invoku-toolbar { display: flex; flex-wrap: wrap; gap: 10px; margin-bottom: 16px; align-items: center; }
.invoku-toolbar input, .invoku-toolbar select { padding: 9px 12px; border: 1px solid #cbd5e1; border-radius: 8px; background: #fff; }
.invoku-toolbar input { min-width: 260px; }
.invoku-check { display: flex; align-items: center; gap: 6px; font-size: 13px; color: #334155; }
.invoku-table { width: 100%; border-collapse: collapse; font-size: 13px; }
.invoku-table th, .invoku-table td { text-align: left; padding: 10px 8px; border-bottom: 1px solid #e2e8f0; }
.invoku-table th { color: #64748b; font-weight: 600; }
.text-danger { color: #dc2626; }
.text-ok { color: #059669; }
.invoku-badge { font-size: 11px; font-weight: 700; padding: 2px 8px; border-radius: 99px; }
.invoku-badge.in { background: #dcfce7; color: #166534; }
.invoku-badge.out { background: #fee2e2; color: #991b1b; }
.invoku-actions button { margin-right: 6px; padding: 4px 8px; border: 1px solid #cbd5e1; border-radius: 6px; background: #fff; cursor: pointer; font-size: 12px; }
.invoku-actions button.danger { color: #dc2626; border-color: #fecaca; }
.invoku-pagination { display: flex; justify-content: space-between; align-items: center; margin-top: 14px; font-size: 13px; color: #64748b; }
.invoku-pagination button { margin-left: 6px; padding: 6px 12px; border: 1px solid #cbd5e1; border-radius: 6px; background: #fff; cursor: pointer; }
.invoku-pagination button:disabled { opacity: 0.4; cursor: not-allowed; }
.invoku-form { display: flex; flex-direction: column; gap: 12px; }
.invoku-form label { display: flex; flex-direction: column; gap: 4px; font-size: 13px; color: #334155; }
.invoku-form input, .invoku-form select { padding: 9px 12px; border: 1px solid #cbd5e1; border-radius: 8px; }
.invoku-form-row { display: grid; grid-template-columns: 1fr 1fr; gap: 10px; }
.invoku-btn-primary { background: #2563eb; color: #fff; border: none; padding: 10px 16px; border-radius: 8px; font-weight: 600; cursor: pointer; }
.invoku-btn-secondary { background: #e2e8f0; color: #0f172a; border: none; padding: 10px 16px; border-radius: 8px; font-weight: 600; cursor: pointer; }
.invoku-error { color: #dc2626; font-size: 13px; margin: 0; }
.invoku-demo-box { margin-top: 16px; display: flex; gap: 8px; align-items: center; font-size: 12px; color: #64748b; }
.invoku-demo-box button { padding: 4px 10px; border: 1px solid #cbd5e1; border-radius: 6px; background: #f8fafc; cursor: pointer; }
.invoku-modal-overlay { position: fixed; inset: 0; background: rgba(15,23,42,0.55); display: flex; align-items: center; justify-content: center; padding: 16px; z-index: 40; }
.invoku-modal { width: 100%; max-width: 480px; background: #fff; border-radius: 14px; padding: 24px; }
.invoku-modal h3 { margin: 0 0 16px; }
.invoku-modal-actions { display: flex; justify-content: flex-end; gap: 8px; margin-top: 8px; }
</style>