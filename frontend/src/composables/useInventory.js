
import { ref, computed } from 'vue'

const API_URL = 'http://localhost:8000/barang'

export function useInventory() {
  // ==========================================
  // 1. STATE
  // ==========================================

  const barang = ref([])
  const loading = ref(false)
  const error = ref('')
  const successMessage = ref('')

  const searchQuery = ref('')
  const selectedCategory = ref('Semua Kategori')
  const selectedStatus = ref('Semua Status')
  const sortOrder = ref('asc')

  // ==========================================
  // 2. STOCK STATUS
  // ==========================================

  const getStockStatus = (jumlahStok) => {
    if (jumlahStok === 0) return 'Habis'
    if (jumlahStok <= 10) return 'Menipis'
    return 'Aman'
  }

  // ==========================================
  // 3. FETCH DATA FROM FASTAPI
  // ==========================================

  const fetchBarang = async () => {
    loading.value = true
    error.value = ''

    try {
      const response = await fetch(API_URL)

      if (!response.ok) {
        throw new Error('Unable to load inventory data.')
      }

      barang.value = await response.json()
    } catch (err) {
      error.value = err.message || 'Unable to connect to the server.'
    } finally {
      loading.value = false
    }
  }

  // ==========================================
  // 4. DASHBOARD KPI
  // ==========================================

  const totalBarang = computed(() => barang.value.length)

  const stokMenipisHabis = computed(() => {
    return barang.value.filter(item => item.jumlah_stok <= 10).length
  })

  const jumlahKategori = computed(() => {
    return new Set(barang.value.map(item => item.kategori)).size
  })

  const totalUnit = computed(() => {
    return barang.value.reduce(
      (total, item) => total + item.jumlah_stok,
      0
    )
  })

  // ==========================================
  // 5. CATEGORY SUMMARY
  // ==========================================

  const kategoriList = computed(() => {
    return [...new Set(barang.value.map(item => item.kategori))]
      .filter(Boolean)
      .sort((a, b) => a.localeCompare(b, 'en'))
  })

  const categorySummary = computed(() => {
    const summary = barang.value.reduce((result, item) => {
      const category = item.kategori

      if (!result[category]) {
        result[category] = {
          nama: category,
          jumlahBarang: 0,
          totalUnit: 0,
          habis: 0,
          menipis: 0,
          aman: 0
        }
      }

      result[category].jumlahBarang += 1
      result[category].totalUnit += item.jumlah_stok

      const status = getStockStatus(item.jumlah_stok)
      result[category][status.toLowerCase()] += 1

      return result
    }, {})

    return Object.values(summary).sort(
      (a, b) => b.jumlahBarang - a.jumlahBarang
    )
  })

  // ==========================================
  // 6. STORAGE LOCATION SUMMARY
  // ==========================================

  const locationSummary = computed(() => {
    const summary = barang.value.reduce((result, item) => {
      const location = item.lokasi_gudang || 'Belum ditentukan'

      if (!result[location]) {
        result[location] = {
          nama: location,
          jumlahBarang: 0,
          totalUnit: 0
        }
      }

      result[location].jumlahBarang += 1
      result[location].totalUnit += item.jumlah_stok

      return result
    }, {})

    return Object.values(summary).sort(
      (a, b) => b.totalUnit - a.totalUnit
    )
  })

  // ==========================================
  // 7. STOCK STATUS SUMMARY
  // ==========================================

  const stockSummary = computed(() => {
    return barang.value.reduce(
      (result, item) => {
        const status = getStockStatus(item.jumlah_stok)
        result[status.toLowerCase()] += 1
        return result
      },
      {
        aman: 0,
        menipis: 0,
        habis: 0
      }
    )
  })

  // ==========================================
  // 8. SEARCH, FILTER, AND SORT
  // ==========================================

  const filteredBarang = computed(() => {
    return barang.value.filter(item => {
      const keyword = searchQuery.value.trim().toLowerCase()

      const matchSearch =
        item.nama.toLowerCase().includes(keyword) ||
        item.kategori.toLowerCase().includes(keyword)

      const matchCategory =
        selectedCategory.value === 'Semua Kategori' ||
        item.kategori === selectedCategory.value

      const matchStatus =
        selectedStatus.value === 'Semua Status' ||
        getStockStatus(item.jumlah_stok) === selectedStatus.value

      return matchSearch && matchCategory && matchStatus
    })
  })

  const sortedBarang = computed(() => {
    return [...filteredBarang.value].sort((a, b) => {
      const comparison = a.nama.localeCompare(b.nama, 'en')

      return sortOrder.value === 'asc'
        ? comparison
        : -comparison
    })
  })

  // ==========================================
  // 9. RESTOCK PRIORITY
  // ==========================================

  const restockItems = computed(() => {
    return barang.value
      .filter(item => item.jumlah_stok <= 10)
      .sort((a, b) => a.jumlah_stok - b.jumlah_stok)
  })

  // ==========================================
  // 10. ADD INVENTORY ITEM
  // ==========================================

  const addBarang = async (data) => {
    error.value = ''
    successMessage.value = ''

    try {
      const response = await fetch(API_URL, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json'
        },
        body: JSON.stringify(data)
      })

      if (!response.ok) {
        const result = await response.json()
        const detail = result.detail

        throw new Error(
          typeof detail === 'string'
            ? detail
            : 'Unable to add the inventory item. Please check the input.'
        )
      }

      await fetchBarang()

      if (error.value) {
        throw new Error(error.value)
      }

      successMessage.value = 'Inventory item added successfully.'
      return true
    } catch (err) {
      error.value = err.message || 'An unexpected error occurred.'
      return false
    }
  }

  // ==========================================
  // 11. DELETE INVENTORY ITEM
  // ==========================================

  const deleteBarang = async (id) => {
    error.value = ''
    successMessage.value = ''

    try {
      const response = await fetch(`${API_URL}/${id}`, {
        method: 'DELETE'
      })

      if (!response.ok) {
        throw new Error('Unable to delete the inventory item.')
      }

      await fetchBarang()

      if (error.value) {
        throw new Error(error.value)
      }

      successMessage.value = 'Inventory item deleted successfully.'
      return true
    } catch (err) {
      error.value = err.message || 'An unexpected error occurred.'
      return false
    }
  }

  // ==========================================
  // 12. RETURN DATA AND FUNCTIONS
  // ==========================================

  return {
    barang,
    loading,
    error,
    successMessage,

    searchQuery,
    selectedCategory,
    selectedStatus,
    sortOrder,

    getStockStatus,
    fetchBarang,

    totalBarang,
    stokMenipisHabis,
    jumlahKategori,
    totalUnit,

    kategoriList,
    categorySummary,
    locationSummary,
    stockSummary,

    filteredBarang,
    sortedBarang,
    restockItems,

    addBarang,
    deleteBarang
  }
}
