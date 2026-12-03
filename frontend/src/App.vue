<script setup>
import { ref, computed, onMounted } from 'vue'

// Endpoint backend
const API_BASE = import.meta.env.DEV
  ? 'http://127.0.0.1:8000/barang'
  : '/api/barang'

// Navigation & UI States
const activeTab = ref('dashboard') // 'dashboard' | 'inventory' | 'categories' | 'locations'
const mobileMenuOpen = ref(false)
const highlightedCategory = ref('')
const highlightedRack = ref('')

// Data & Fetch States
const barangList = ref([])
const isLoading = ref(false)
const errorMessage = ref('')

// Dashboard Grafik 1 Filter State
const chart1StatusFilter = ref('all') // 'all' | 'aman' | 'menipis' | 'habis'

// Inventory Filters & Sorting States
const searchQuery = ref('')
const selectedCategory = ref('')
const selectedRack = ref('')
const selectedStatus = ref('') // '' | 'aman' | 'menipis' | 'habis' | 'kritis'
const sortOrder = ref('asc') // 'asc' | 'desc'

// Add Form States
const showAddModal = ref(false)
const isSubmitting = ref(false)
const formBarang = ref({
  nama: '',
  kategori: '',
  jumlah_stok: 0,
  lokasi_gudang: ''
})

// Threshold Helper: 0 = Habis, 1-10 = Menipis, >10 = Aman
const getStatusInfo = (stok) => {
  if (stok === 0) return { key: 'habis', label: 'Habis', badgeClass: 'badge-habis' }
  if (stok <= 10) return { key: 'menipis', label: 'Menipis', badgeClass: 'badge-menipis' }
  return { key: 'aman', label: 'Aman', badgeClass: 'badge-aman' }
}

// Helper Normalisasi Rak: "Rak A1" / "Rak A-02" -> "Rak A", "Rak H1" -> "Rak H"
const normalizeRack = (rawLokasi) => {
  if (!rawLokasi) return 'Lainnya'
  const clean = rawLokasi.trim()
  const match = clean.match(/^(Rak|Area|Zona)\s*([A-Za-z]+)/i)
  if (match) {
    const prefix = match[1].charAt(0).toUpperCase() + match[1].slice(1).toLowerCase()
    const code = match[2].toUpperCase()
    return `${prefix} ${code}`
  }
  return clean.replace(/[-0-9]+$/, '').trim() || clean
}

// 1. GET Data
const fetchBarang = async () => {
  isLoading.value = true
  errorMessage.value = ''
  try {
    const res = await fetch(API_BASE)
    if (!res.ok) throw new Error(`Gagal memuat data dari server (HTTP ${res.status})`)
    const data = await res.json()
    barangList.value = data
  } catch (err) {
    errorMessage.value = err.message || 'Tidak dapat terhubung ke server backend FastAPI.'
  } finally {
    isLoading.value = false
  }
}

// 2. POST Data
const handleCreateBarang = async () => {
  isSubmitting.value = true
  try {
    const payload = {
      nama: formBarang.value.nama.trim(),
      kategori: formBarang.value.kategori.trim(),
      jumlah_stok: Number(formBarang.value.jumlah_stok),
      lokasi_gudang: formBarang.value.lokasi_gudang.trim()
    }
    const res = await fetch(API_BASE, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload)
    })
    if (!res.ok) {
      const errJson = await res.json().catch(() => ({}))
      throw new Error(errJson.detail?.[0]?.msg || 'Validasi gagal saat menyimpan barang.')
    }
    formBarang.value = { nama: '', kategori: '', jumlah_stok: 0, lokasi_gudang: '' }
    showAddModal.value = false
    await fetchBarang()
  } catch (err) {
    alert(err.message)
  } finally {
    isSubmitting.value = false
  }
}

// 3. DELETE Data
const handleDeleteBarang = async (id, nama) => {
  if (!confirm(`Hapus "${nama}" dari inventaris?`)) return
  try {
    const res = await fetch(`${API_BASE}/${id}`, { method: 'DELETE' })
    if (!res.ok) throw new Error('Gagal menghapus barang.')
    await fetchBarang()
  } catch (err) {
    alert(err.message)
  }
}

// ==========================================
// COMPUTED: 4 KPI UTAMA
// ==========================================
const totalBarang = computed(() => barangList.value.length)

const stokMenipisDanHabis = computed(() => {
  return barangList.value.filter((item) => item.jumlah_stok <= 10).length
})

const uniqueCategories = computed(() => {
  const names = barangList.value.map((item) => item.kategori.trim())
  return [...new Set(names)].sort((a, b) => a.localeCompare(b, 'id'))
})

// Daftar semua lokasi detail unik (misal: Rak A1, Rak A2, Area H, dll.)
const uniqueExactLocations = computed(() => {
  const locs = barangList.value.map((item) => item.lokasi_gudang.trim())
  return [...new Set(locs)].sort((a, b) => a.localeCompare(b, 'id'))
})

// Daftar rak yang sudah diringkas (Rak A, Rak B, Area H, dll)
const uniqueRackGroups = computed(() => {
  const racks = barangList.value.map((item) => normalizeRack(item.lokasi_gudang))
  return [...new Set(racks)].sort((a, b) => a.localeCompare(b, 'id'))
})

const totalKategori = computed(() => uniqueCategories.value.length)

const totalUnitStok = computed(() => {
  return barangList.value.reduce((sum, item) => sum + item.jumlah_stok, 0)
})

// ==========================================
// COMPUTED: 4 GRAFIK STORYTELLING
// ==========================================

// Grafik 1 — Semua Kategori + Filter Ambang Batas
const grafik1KategoriFiltered = computed(() => {
  const rows = uniqueCategories.value.map((kat) => {
    const itemsInKat = barangList.value.filter((b) => b.kategori === kat)

    const filteredItems = itemsInKat.filter((b) => {
      if (chart1StatusFilter.value === 'all') return true
      return getStatusInfo(b.jumlah_stok).key === chart1StatusFilter.value
    })

    const count = filteredItems.length
    const totalUnit = filteredItems.reduce((sum, b) => sum + b.jumlah_stok, 0)

    return {
      kategori: kat,
      count,
      totalUnit,
      totalAllInKat: itemsInKat.length
    }
  })

  const maxCount = rows.reduce((max, r) => (r.count > max ? r.count : max), 1)
  return rows
    .map((r) => ({
      ...r,
      percentWidth: r.count > 0 ? Math.round((r.count / maxCount) * 100) : 0
    }))
    .sort((a, b) => b.count - a.count || a.kategori.localeCompare(b.kategori))
})

// Grafik 2 — Kondisi Stok per Rak Utama (Rak A, Rak B, Rak H, dll)
const grafik2LokasiRak = computed(() => {
  const rows = uniqueRackGroups.value.map((rakGroup) => {
    const items = barangList.value.filter(
      (b) => normalizeRack(b.lokasi_gudang) === rakGroup
    )
    const aman = items.filter((b) => b.jumlah_stok > 10).length
    const menipis = items.filter((b) => b.jumlah_stok > 0 && b.jumlah_stok <= 10).length
    const habis = items.filter((b) => b.jumlah_stok === 0).length
    return {
      rak: rakGroup,
      total: items.length,
      aman,
      menipis,
      habis
    }
  })

  const maxTotal = rows.reduce((max, r) => (r.total > max ? r.total : max), 1)
  return rows.map((r) => ({
    ...r,
    amanHeight: Math.round((r.aman / maxTotal) * 100),
    menipisHeight: Math.round((r.menipis / maxTotal) * 100),
    habisHeight: Math.round((r.habis / maxTotal) * 100)
  }))
})

// Grafik 3 — Matriks Titik Temu: Kategori vs Rak Utama (A, B, C, dll)
const grafik3MatriksKategoriRak = computed(() => {
  return uniqueCategories.value.map((kat) => {
    const cells = uniqueRackGroups.value.map((rakGroup) => {
      const matched = barangList.value.filter(
        (b) => b.kategori === kat && normalizeRack(b.lokasi_gudang) === rakGroup
      )
      const totalUnit = matched.reduce((sum, b) => sum + b.jumlah_stok, 0)
      const kritisCount = matched.filter((b) => b.jumlah_stok <= 10).length
      const habisCount = matched.filter((b) => b.jumlah_stok === 0).length

      let cellLevel = 'empty'
      if (matched.length > 0) {
        if (habisCount > 0) cellLevel = 'danger'
        else if (kritisCount > 0) cellLevel = 'warning'
        else cellLevel = 'safe'
      }

      return {
        rak: rakGroup,
        itemCount: matched.length,
        totalUnit,
        kritisCount,
        habisCount,
        cellLevel
      }
    })
    return { kategori: kat, cells }
  })
})

// Grafik 4 — Nama Barang Prioritas Restock
const grafik4PrioritasRestock = computed(() => {
  return [...barangList.value]
    .filter((item) => item.jumlah_stok <= 10)
    .sort((a, b) => a.jumlah_stok - b.jumlah_stok || a.nama.localeCompare(b.nama))
    .slice(0, 6)
    .map((item) => ({
      ...item,
      status: getStatusInfo(item.jumlah_stok),
      fillPercent: Math.min(100, Math.round((item.jumlah_stok / 11) * 100))
    }))
})

// ==========================================
// COMPUTED: TAB KATEGORI & TAB LOKASI
// ==========================================
const categoryCards = computed(() => {
  return uniqueCategories.value.map((kat) => {
    const items = barangList.value.filter((b) => b.kategori === kat)
    const totalUnit = items.reduce((sum, b) => sum + b.jumlah_stok, 0)
    const aman = items.filter((b) => b.jumlah_stok > 10).length
    const menipis = items.filter((b) => b.jumlah_stok > 0 && b.jumlah_stok <= 10).length
    const habis = items.filter((b) => b.jumlah_stok === 0).length
    const healthyPct = items.length ? Math.round((aman / items.length) * 100) : 0

    let overallStatus = { label: 'Aman', badgeClass: 'badge-aman' }
    if (habis > 0) overallStatus = { label: 'Habis', badgeClass: 'badge-habis' }
    else if (menipis > 0) overallStatus = { label: 'Menipis', badgeClass: 'badge-menipis' }

    return {
      kategori: kat,
      itemCount: items.length,
      totalUnit,
      aman,
      menipis,
      habis,
      healthyPct,
      overallStatus
    }
  })
})

const locationCards = computed(() => {
  return uniqueRackGroups.value.map((rakGroup) => {
    const items = barangList.value.filter(
      (b) => normalizeRack(b.lokasi_gudang) === rakGroup
    )
    const totalUnit = items.reduce((sum, b) => sum + b.jumlah_stok, 0)
    const aman = items.filter((b) => b.jumlah_stok > 10).length
    const menipis = items.filter((b) => b.jumlah_stok > 0 && b.jumlah_stok <= 10).length
    const habis = items.filter((b) => b.jumlah_stok === 0).length
    const subLocations = [...new Set(items.map((b) => b.lokasi_gudang.trim()))].sort()
    const healthyPct = items.length ? Math.round((aman / items.length) * 100) : 0

    let overallStatus = { label: 'Aman', badgeClass: 'badge-aman' }
    if (habis > 0) overallStatus = { label: 'Habis', badgeClass: 'badge-habis' }
    else if (menipis > 0) overallStatus = { label: 'Menipis', badgeClass: 'badge-menipis' }

    return {
      rak: rakGroup,
      subLocations,
      itemCount: items.length,
      totalUnit,
      aman,
      menipis,
      habis,
      healthyPct,
      overallStatus
    }
  })
})

// ==========================================
// COMPUTED: TAB INVENTARIS
// ==========================================
const filteredBarang = computed(() => {
  const q = searchQuery.value.trim().toLowerCase()
  return barangList.value.filter((item) => {
    const matchText =
      !q ||
      item.nama.toLowerCase().includes(q) ||
      item.kategori.toLowerCase().includes(q)

    const matchKat = !selectedCategory.value || item.kategori === selectedCategory.value
    const matchRak =
      !selectedRack.value || normalizeRack(item.lokasi_gudang) === selectedRack.value

    const statusKey = getStatusInfo(item.jumlah_stok).key
    const matchStatus =
      !selectedStatus.value ||
      (selectedStatus.value === 'kritis'
        ? item.jumlah_stok <= 10
        : statusKey === selectedStatus.value)

    return matchText && matchKat && matchRak && matchStatus
  })
})

const sortedBarang = computed(() => {
  return [...filteredBarang.value].sort((a, b) => {
    const cmp = a.nama.localeCompare(b.nama, 'id', { sensitivity: 'base' })
    return sortOrder.value === 'asc' ? cmp : -cmp
  })
})

// ==========================================
// NAVIGASI & INTERAKSI DRILL-DOWN
// ==========================================
const switchTab = (tab) => {
  activeTab.value = tab
  mobileMenuOpen.value = false
}

const resetInventoryFilters = () => {
  searchQuery.value = ''
  selectedCategory.value = ''
  selectedRack.value = ''
  selectedStatus.value = ''
}

// Grafik 1 -> Tab Kategori
const goToCategoryTab = (kategori) => {
  highlightedCategory.value = kategori
  switchTab('categories')
}

// Grafik 2 -> Tab Lokasi
const goToLocationTab = (rakGroup) => {
  highlightedRack.value = rakGroup
  switchTab('locations')
}

// Grafik 3 (Matriks) -> Tab Inventaris filter Kategori + Rak
const goToInventoryByMatrix = (kategori, rakGroup) => {
  resetInventoryFilters()
  selectedCategory.value = kategori
  selectedRack.value = rakGroup
  switchTab('inventory')
}

// Grafik 4 (Restock) -> Tab Inventaris
const goToInventoryRestock = (namaBarang = '') => {
  resetInventoryFilters()
  selectedStatus.value = 'kritis'
  if (namaBarang) searchQuery.value = namaBarang
  switchTab('inventory')
}

// Kartu Kategori -> Tab Inventaris
const goToInventoryByCategory = (kategori) => {
  resetInventoryFilters()
  selectedCategory.value = kategori
  switchTab('inventory')
}

// Kartu Lokasi -> Tab Inventaris
const goToInventoryByRack = (rakGroup) => {
  resetInventoryFilters()
  selectedRack.value = rakGroup
  switchTab('inventory')
}

onMounted(() => {
  fetchBarang()
})
</script>

<template>
  <div class="layout">
    <!-- Mobile Header -->
    <header class="mobile-topbar">
      <div class="brand-inline">
        <span class="brand-logo">I</span>
        <strong>INVOKU</strong>
      </div>
      <button class="hamburger-btn" @click="mobileMenuOpen = !mobileMenuOpen" aria-label="Buka Menu">
        {{ mobileMenuOpen ? '✕' : '☰' }}
      </button>
    </header>

    <!-- Sidebar -->
    <aside class="sidebar" :class="{ open: mobileMenuOpen }">
      <div>
        <div class="sidebar-brand">
          <div class="brand-logo">I</div>
          <div>
            <div class="brand-title">INVOKU</div>
            <div class="brand-sub">Inventory Management</div>
          </div>
        </div>

        <div class="menu-section">
          <nav class="nav-list">
            <button
              class="nav-item"
              :class="{ active: activeTab === 'dashboard' }"
              @click="switchTab('dashboard')"
            >
              <span>▤</span> Dashboard
            </button>
            <button
              class="nav-item"
              :class="{ active: activeTab === 'inventory' }"
              @click="switchTab('inventory')"
            >
              <span>◫</span> Inventaris
            </button>
            <button
              class="nav-item"
              :class="{ active: activeTab === 'categories' }"
              @click="switchTab('categories')"
            >
              <span>⫼</span> Kategori
            </button>
            <button
              class="nav-item"
              :class="{ active: activeTab === 'locations' }"
              @click="switchTab('locations')"
            >
              <span>⌖</span> Lokasi
            </button>
          </nav>
        </div>
      </div>

      <!-- Legenda Ambang Batas Stok -->
      <div class="threshold-box">
        <div class="threshold-title">Ambang Batas Stok</div>
        <div class="threshold-row">
          <span><i class="dot dot-aman"></i> Aman</span>
          <strong>11+ unit</strong>
        </div>
        <div class="threshold-row">
          <span><i class="dot dot-menipis"></i> Menipis</span>
          <strong>1–10 unit</strong>
        </div>
        <div class="threshold-row">
          <span><i class="dot dot-habis"></i> Habis</span>
          <strong>0 unit</strong>
        </div>
      </div>
    </aside>

    <!-- Main Content -->
    <main class="main-content">
      <div class="topbar">
        <div class="breadcrumb">
          Invoku /
          <strong>
            {{
              activeTab === 'dashboard'
                ? 'Dashboard'
                : activeTab === 'inventory'
                ? 'Inventaris'
                : activeTab === 'categories'
                ? 'Kategori'
                : 'Lokasi'
            }}
          </strong>
        </div>
        <div class="topbar-right">
          <button class="btn btn-outline btn-sm" @click="fetchBarang" :disabled="isLoading">
            ↻ Refresh
          </button>
          <div class="user-chip">
            <span class="avatar">A</span>
            <div class="user-meta">
              <strong>Administrator</strong>
              <small>Inventory Manager</small>
            </div>
          </div>
        </div>
      </div>

      <!-- Loading / Error -->
      <div v-if="isLoading" class="state-panel">
        Memuat data inventaris dari server...
      </div>

      <div v-else-if="errorMessage" class="state-panel state-error">
        <p><strong>Gagal Terhubung ke Backend:</strong> {{ errorMessage }}</p>
        <button class="btn btn-primary" @click="fetchBarang">Coba Lagi</button>
      </div>

      <!-- ========================================================= -->
      <!-- TAB 1: DASHBOARD                                          -->
      <!-- ========================================================= -->
      <div v-else-if="activeTab === 'dashboard'" class="page-wrap">
        <div class="page-header">
          <h1>Dashboard</h1>
          <p class="page-desc">
            Ringkasan operasional stok gudang, distribusi kategori dan rak penyimpanan, serta daftar prioritas pengisian ulang..
          </p>
        </div>

        <!-- 4 KPI TILES -->
        <section class="kpi-grid">
          <div class="kpi-card">
            <div class="kpi-head">
              <span>Total Barang</span>
              <span class="kpi-icon">◫</span>
            </div>
            <div class="kpi-num">{{ totalBarang }}</div>
            <div class="kpi-foot">Total jenis item terdaftar</div>
          </div>

          <div class="kpi-card kpi-alarm clickable" @click="goToInventoryRestock()">
            <div class="kpi-head">
              <span>Stok Menipis &amp; Habis</span>
              <span class="kpi-icon alarm-icon">!</span>
            </div>
            <div class="kpi-num">{{ stokMenipisDanHabis }}</div>
            <div class="kpi-foot">Barang berstatus menipis atau habis </div>
          </div>

          <div class="kpi-card">
            <div class="kpi-head">
              <span>Total Kategori</span>
              <span class="kpi-icon">⫼</span>
            </div>
            <div class="kpi-num">{{ totalKategori }}</div>
            <div class="kpi-foot">Jumlah kelompok kategori barang</div>
          </div>

          <div class="kpi-card">
            <div class="kpi-head">
              <span>Total Unit Stok</span>
              <span class="kpi-icon">▤</span>
            </div>
            <div class="kpi-num">{{ totalUnitStok }}</div>
            <div class="kpi-foot">Akumulasi unit fisik di rak</div>
          </div>
        </section>

        <!-- BARIS GRAFIK 1 & 2 -->
        <section class="charts-row">
          <!-- GRAFIK 1: SEMUA KATEGORI + FILTER AMBANG BATAS -->
          <div class="card">
            <div class="card-head">
              <div>
                <h2>Distribusi Stok per Kategori</h2>
                <p>Pilih baris kategori untuk melihat rincian stok.</p>
              </div>
              <select
                v-model="chart1StatusFilter"
                class="filter-compact"
                aria-label="Filter status kategori"
              >
                <option value="all">Semua Status</option>
                <option value="aman">Aman (11+)</option>
                <option value="menipis">Menipis (1–10)</option>
                <option value="habis">Habis (0)</option>
              </select>
            </div>

            <div class="h-bar-list">
              <div
                v-for="row in grafik1KategoriFiltered"
                :key="row.kategori"
                class="h-bar-item clickable"
                @click="goToCategoryTab(row.kategori)"
              >
                <div class="h-bar-top">
                  <strong>{{ row.kategori }}</strong>
                  <span>
                    <strong>{{ row.count }} barang</strong>
                    <small class="muted"> ({{ row.totalUnit }} unit)</small>
                  </span>
                </div>
                <div class="h-bar-track">
                  <div
                    class="h-bar-fill"
                    :class="
                      chart1StatusFilter === 'habis'
                        ? 'fill-danger'
                        : chart1StatusFilter === 'menipis'
                        ? 'fill-warning'
                        : chart1StatusFilter === 'aman'
                        ? 'fill-safe'
                        : 'fill-primary'
                    "
                    :style="{ width: (row.count > 0 ? Math.max(6, row.percentWidth) : 0) + '%' }"
                  ></div>
                </div>
              </div>
            </div>
          </div>

          <!-- GRAFIK 2: KONDISI STOK PER LOKASI RAK -->
          <div class="card">
            <div class="card-head">
              <div>
                <h2>Status Ketersediaan per Rak</h2>
                <p>Pilih batang rak untuk meninjau detail penyimpanan pada halaman Lokasi.</p>
              </div>
            </div>

            <div class="col-chart-scroll">
              <div class="col-chart-wrap">
                <div
                  v-for="r in grafik2LokasiRak"
                  :key="r.rak"
                  class="col-item clickable"
                  @click="goToLocationTab(r.rak)"
                >
                  <span class="col-total">{{ r.total }}</span>
                  <div class="col-track">
                    <div
                      v-if="r.habis > 0"
                      class="col-seg seg-habis"
                      :style="{ height: r.habisHeight + '%' }"
                      :title="`Habis: ${r.habis}`"
                    ></div>
                    <div
                      v-if="r.menipis > 0"
                      class="col-seg seg-menipis"
                      :style="{ height: r.menipisHeight + '%' }"
                      :title="`Menipis: ${r.menipis}`"
                    ></div>
                    <div
                      v-if="r.aman > 0"
                      class="col-seg seg-aman"
                      :style="{ height: r.amanHeight + '%' }"
                      :title="`Aman: ${r.aman}`"
                    ></div>
                  </div>
                  <span class="col-label">{{ r.rak }}</span>
                </div>
              </div>
            </div>

            <div class="legend-inline">
              <span><i class="dot dot-aman"></i> Aman</span>
              <span><i class="dot dot-menipis"></i> Menipis</span>
              <span><i class="dot dot-habis"></i> Habis</span>
            </div>
          </div>
        </section>

        <!-- BARIS GRAFIK 3 & 4 -->
        <section class="charts-row">
          <!-- GRAFIK 3: TITIK TEMU KATEGORI VS LOKASI RAK -->
          <div class="card">
            <div class="card-head">
              <div>
                <h2>Matriks Kategori & Lokasi Rak</h2>
                <p>Pilih sel berwarna untuk memfilter daftar barang berdasarkan kategori dan rak terkait.</p>
              </div>
            </div>

            <div class="matrix-scroll">
              <table class="matrix-table">
                <thead>
                  <tr>
                    <th></th>
                    <th v-for="rak in uniqueRackGroups" :key="rak">
                      {{ rak.replace('Rak ', '').replace('Area ', '') }}
                    </th>
                  </tr>
                </thead>
                <tbody>
                  <tr v-for="row in grafik3MatriksKategoriRak" :key="row.kategori">
                    <td class="matrix-row-label">{{ row.kategori }}</td>
                    <td v-for="cell in row.cells" :key="cell.rak">
                      <button
                        v-if="cell.itemCount > 0"
                        class="matrix-cell"
                        :class="'cell-' + cell.cellLevel"
                        @click="goToInventoryByMatrix(row.kategori, cell.rak)"
                        :title="`${row.kategori} di ${cell.rak}: ${cell.itemCount} item (${cell.totalUnit} unit)`"
                      >
                        <strong>{{ cell.itemCount }}</strong>
                        <small>{{ cell.totalUnit }}u</small>
                      </button>
                      <span v-else class="matrix-empty">-</span>
                    </td>
                  </tr>
                </tbody>
              </table>
            </div>

            <div class="legend-inline">
              <span><i class="box-leg cell-safe"></i> Aman</span>
              <span><i class="box-leg cell-warning"></i> Menipis</span>
              <span><i class="box-leg cell-danger"></i> Habis</span>
            </div>
          </div>

          <!-- GRAFIK 4: NAMA BARANG PRIORITAS RESTOCK -->
          <div class="card">
            <div class="card-head">
              <div>
                <h2>Prioritas Pengisian Ulang (Restock)</h2>
                <p>Daftar item dengan sisa stok terendah.</p>
              </div>
              <button class="btn-link" @click="goToInventoryRestock()">
                Lihat Semua →
              </button>
            </div>

            <div class="restock-list">
              <div
                v-for="(item, idx) in grafik4PrioritasRestock"
                :key="item.id"
                class="restock-item clickable"
                @click="goToInventoryRestock(item.nama)"
              >
                <div class="restock-rank">{{ idx + 1 }}</div>
                <div class="restock-body">
                  <div class="restock-top">
                    <strong>{{ item.nama }}</strong>
                    <span class="badge" :class="item.status.badgeClass">
                      {{ item.jumlah_stok }} unit • {{ item.status.label }}
                    </span>
                  </div>
                  <div class="restock-meta">
                    <span>{{ item.kategori }}</span> • <span>{{ item.lokasi_gudang }}</span>
                  </div>
                  <div class="h-bar-track sm-track">
                    <div
                      class="h-bar-fill"
                      :class="item.jumlah_stok === 0 ? 'fill-danger' : 'fill-warning'"
                      :style="{ width: Math.max(6, item.fillPercent) + '%' }"
                    ></div>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </section>
      </div>

      <!-- ========================================================= -->
      <!-- TAB 2: INVENTARIS                                         -->
      <!-- ========================================================= -->
      <div v-else-if="activeTab === 'inventory'" class="page-wrap">
        <div class="page-header flex-between">
          <div>
            <h1>Manajemen Inventaris</h1>
            <p class="page-desc">Pantau ketersediaan stok, lakukan pencarian dan penyaringan data, serta kelola penambahan maupun penghapusan item gudang.</p>
          </div>
          <button class="btn btn-primary" @click="showAddModal = !showAddModal">
            {{ showAddModal ? '✕ Tutup Form' : '+ Tambah Barang' }}
          </button>
        </div>

        <!-- Form Tambah Barang -->
        <div v-if="showAddModal" class="card form-panel">
          <h3>Tambah Item Baru</h3>
          <form @submit.prevent="handleCreateBarang" class="grid-form">
            <div class="field">
              <label>Nama Barang *</label>
              <input
                v-model="formBarang.nama"
                type="text"
                required
                minlength="2"
                placeholder="Contoh: Monitor Dell 24"
              />
            </div>

            <div class="field">
              <label>Kategori *</label>
              <input
                v-model="formBarang.kategori"
                list="opsi-kategori"
                type="text"
                required
                minlength="2"
                placeholder="Pilih atau ketik kategori..."
              />
              <datalist id="opsi-kategori">
                <option v-for="kat in uniqueCategories" :key="kat" :value="kat" />
              </datalist>
            </div>

            <div class="field">
              <label>Jumlah Stok *</label>
              <input v-model.number="formBarang.jumlah_stok" type="number" required min="0" />
            </div>

            <div class="field">
              <label>Lokasi Gudang *</label>
              <input
                v-model="formBarang.lokasi_gudang"
                list="opsi-lokasi"
                type="text"
                required
                minlength="2"
                placeholder="Pilih atau ketik lokasi rak..."
              />
              <datalist id="opsi-lokasi">
                <option v-for="loc in uniqueExactLocations" :key="loc" :value="loc" />
              </datalist>
            </div>

            <div class="form-footer">
              <button type="submit" class="btn btn-primary" :disabled="isSubmitting">
                {{ isSubmitting ? 'Menyimpan...' : 'Simpan Barang' }}
              </button>
            </div>
          </form>
        </div>

        <!-- Toolbar -->
        <div class="card">
          <div class="toolbar">
            <input
              v-model="searchQuery"
              type="text"
              class="input-search"
              placeholder="Cari nama barang atau kategori..."
            />

            <select v-model="selectedCategory" class="input-select">
              <option value="">Semua Kategori</option>
              <option v-for="kat in uniqueCategories" :key="kat" :value="kat">{{ kat }}</option>
            </select>

            <select v-model="selectedRack" class="input-select">
              <option value="">Semua Lokasi</option>
              <option v-for="rak in uniqueRackGroups" :key="rak" :value="rak">{{ rak }}</option>
            </select>

            <select v-model="selectedStatus" class="input-select">
              <option value="">Semua Status</option>
              <option value="aman">Aman</option>
              <option value="menipis">Menipis</option>
              <option value="habis">Habis</option>
            </select>

            <button
              class="btn btn-outline"
              @click="sortOrder = sortOrder === 'asc' ? 'desc' : 'asc'"
            >
              Nama: {{ sortOrder === 'asc' ? 'A–Z ↑' : 'Z–A ↓' }}
            </button>

            <button
              v-if="searchQuery || selectedCategory || selectedRack || selectedStatus"
              class="btn btn-ghost"
              @click="resetInventoryFilters"
            >
              Reset Filter
            </button>
          </div>

          <div class="table-info">
            Menampilkan <strong>{{ sortedBarang.length }}</strong> dari {{ totalBarang }} barang
          </div>

          <div v-if="sortedBarang.length === 0" class="empty-box">
            <p>Tidak ada barang yang cocok dengan filter saat ini.</p>
            <button class="btn btn-outline btn-sm" @click="resetInventoryFilters">Tampilkan Semua</button>
          </div>

          <div v-else class="table-responsive">
            <table class="data-table">
              <thead>
                <tr>
                  <th>ID</th>
                  <th>Nama Barang</th>
                  <th>Kategori</th>
                  <th>Lokasi Gudang</th>
                  <th>Stok</th>
                  <th>Status</th>
                  <th>Aksi</th>
                </tr>
              </thead>
              <tbody>
                <tr v-for="item in sortedBarang" :key="item.id">
                  <td class="muted">#{{ String(item.id).padStart(3, '0') }}</td>
                  <td><strong>{{ item.nama }}</strong></td>
                  <td>{{ item.kategori }}</td>
                  <td>{{ item.lokasi_gudang }}</td>
                  <td>{{ item.jumlah_stok }} unit</td>
                  <td>
                    <span class="badge" :class="getStatusInfo(item.jumlah_stok).badgeClass">
                      {{ getStatusInfo(item.jumlah_stok).label }}
                    </span>
                  </td>
                  <td>
                    <button class="btn-act del" @click="handleDeleteBarang(item.id, item.nama)">
                      Hapus
                    </button>
                  </td>
                </tr>
              </tbody>
            </table>
          </div>
        </div>
      </div>

      <!-- ========================================================= -->
      <!-- TAB 3: KATEGORI                                           -->
      <!-- ========================================================= -->
      <div v-else-if="activeTab === 'categories'" class="page-wrap">
        <div class="page-header">
          <h1>Kategori Inventaris</h1>
          <p class="page-desc">
            Ringkasan distribusi unit dan rasio ketersediaan stok pada setiap kelompok barang. Pilih kartu kategori untuk menyaring daftar item.
          </p>
        </div>

        <div class="overview-grid">
          <div
            v-for="cat in categoryCards"
            :key="cat.kategori"
            class="card overview-card clickable"
            :class="{ highlighted: highlightedCategory === cat.kategori }"
            @click="goToInventoryByCategory(cat.kategori)"
          >
            <div class="ov-top">
              <div>
                <h3>{{ cat.kategori }}</h3>
                <small class="muted">{{ cat.itemCount }} jenis barang</small>
              </div>
              <span class="badge" :class="cat.overallStatus.badgeClass">
                {{ cat.overallStatus.label }}
              </span>
            </div>

            <div class="ov-metrics">
              <div>
                <small class="muted">Total Stok</small>
                <div class="ov-num">{{ cat.totalUnit }} <small>unit</small></div>
              </div>
              <div>
                <small class="muted">Barang Kritis</small>
                <div class="ov-num text-danger">{{ cat.menipis + cat.habis }} <small>item</small></div>
              </div>
            </div>

            <div class="ov-progress-label">
              <span>Rasio Stok Aman</span>
              <strong>{{ cat.healthyPct }}%</strong>
            </div>
            <div class="h-bar-track">
              <div class="h-bar-fill fill-primary" :style="{ width: cat.healthyPct + '%' }"></div>
            </div>

            <div class="ov-legend">
              <span><i class="dot dot-aman"></i> Aman {{ cat.aman }}</span>
              <span><i class="dot dot-menipis"></i> Menipis {{ cat.menipis }}</span>
              <span><i class="dot dot-habis"></i> Habis {{ cat.habis }}</span>
            </div>
          </div>
        </div>
      </div>

      <!-- ========================================================= -->
      <!-- TAB 4: LOKASI                                             -->
      <!-- ========================================================= -->
      <div v-else-if="activeTab === 'locations'" class="page-wrap">
        <div class="page-header">
          <h1>Lokasi Gudang</h1>
          <p class="page-desc">
            Pemetaan kapasitas penyimpanan dan status ketersediaan stok pada setiap rak utama. Pilih kartu lokasi untuk menyaring daftar item yang tersimpan.
          </p>
        </div>

        <div class="overview-grid">
          <div
            v-for="loc in locationCards"
            :key="loc.rak"
            class="card overview-card clickable"
            :class="{ highlighted: highlightedRack === loc.rak }"
            @click="goToInventoryByRack(loc.rak)"
          >
            <div class="ov-top">
              <div>
                <h3>{{ loc.rak }}</h3>
                <small class="muted">
                  {{ loc.itemCount }} barang ({{ loc.subLocations.join(', ') }})
                </small>
              </div>
              <span class="badge" :class="loc.overallStatus.badgeClass">
                {{ loc.overallStatus.label }}
              </span>
            </div>

            <div class="ov-metrics">
              <div>
                <small class="muted">Total Unit</small>
                <div class="ov-num">{{ loc.totalUnit }} <small>unit</small></div>
              </div>
              <div>
                <small class="muted">Perlu Restock</small>
                <div class="ov-num text-danger">{{ loc.menipis + loc.habis }} <small>item</small></div>
              </div>
            </div>

            <div class="ov-progress-label">
              <span>Rasio Stok Aman</span>
              <strong>{{ loc.healthyPct }}%</strong>
            </div>
            <div class="h-bar-track">
              <div class="h-bar-fill fill-safe" :style="{ width: loc.healthyPct + '%' }"></div>
            </div>

            <div class="ov-legend">
              <span><i class="dot dot-aman"></i> Aman {{ loc.aman }}</span>
              <span><i class="dot dot-menipis"></i> Menipis {{ loc.menipis }}</span>
              <span><i class="dot dot-habis"></i> Habis {{ loc.habis }}</span>
            </div>
          </div>
        </div>
      </div>
    </main>
  </div>
</template>