import axios from 'axios'

const api = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8000',
  headers: {
    'Content-Type': 'application/json',
  },
})

// Otomatis kirim JWT Token di setiap request
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('invoku_token')
    if (token) {
      config.headers.Authorization = `Bearer ${token}`
    }
    return config
  },
  (error) => Promise.reject(error)
)

// Jika token expired / invalid (401), bersihkan sesi
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response && error.response.status === 401) {
      localStorage.removeItem('invoku_token')
      localStorage.removeItem('invoku_user')
      window.dispatchEvent(new Event('invoku:unauthorized'))
    }
    return Promise.reject(error)
  }
)

export default api