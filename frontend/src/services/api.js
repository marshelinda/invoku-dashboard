
const API_URL = 'http://127.0.0.1:8000'

export async function getBarang() {
  try {
    const response = await fetch(`${API_URL}/barang`)

    if (!response.ok) {
      throw new Error('Gagal mengambil data inventaris')
    }

    return await response.json()
  } catch (error) {
    throw new Error(error.message || 'Tidak dapat terhubung ke server')
  }
}
