# INVOKU — Inventory Management Dashboard

Aplikasi mini dashboard full-stack berbasis **Vue 3 (Composition API)** dan **FastAPI** untuk memantau ketersediaan stok gudang, distribusi kategori dan lokasi rak, serta pengelolaan data barang inventaris secara asinkron.

---

## Struktur Proyek

```text
invoku-dashboard/
├── backend/
│   ├── data/
│   │   └── seed_barang.json
│   └── main.py
├── frontend/
│   ├── index.html
│   ├── package.json
│   └── src/
│       ├── App.vue
│       ├── main.js
│       └── style.css
├── docs/
│   ├── dashboard.png
│   ├── inventory.png
│   ├── categories.png
│   └── locations.png
└── README.md
```

---

## Teknologi yang Digunakan

- **Frontend:** Vue 3 (`<script setup>`, Composition API), Vite, Vanilla CSS (Flexbox, CSS Grid, Media Queries), dan native `fetch` API.
- **Backend:** Python 3.12, FastAPI, Uvicorn, Pydantic v2, CORS Middleware, serta penyimpanan in-memory Python list dengan seed file JSON.

---

## Cara Menjalankan Aplikasi

### 1. Menjalankan Backend (FastAPI)

Buka terminal, masuk ke direktori `backend`, aktifkan virtual environment, lalu jalankan server Uvicorn.

```bash
cd backend

# Aktifkan virtual environment (Windows)
venv\Scripts\activate

# Atau di macOS/Linux:
# source venv/bin/activate

# Install dependency jika belum terpasang
pip install fastapi uvicorn pydantic

# Jalankan server lokal
uvicorn main:app --reload
```

- **Base URL API:** `http://127.0.0.1:8000`
- **Dokumentasi Interaktif OpenAPI (Swagger UI):** `http://127.0.0.1:8000/docs`

### 2. Menjalankan Frontend (Vue 3 + Vite)

Buka terminal baru, masuk ke direktori `frontend`, install dependency, lalu jalankan Vite development server.

```bash
cd frontend

# Install dependency
npm install

# Jalankan development server
npm run dev
```

- **URL Aplikasi Frontend:** `http://localhost:5173`

---

## Penjelasan Ambang Batas (Threshold) Status Stok

Status ketersediaan setiap barang dihitung secara otomatis pada sisi frontend menggunakan reactive helper berdasarkan nilai `jumlah_stok` yang diterima dari backend.

| Status | Rentang Stok | Indikator Warna | Keterangan Operasional |
|---|---|---|---|
| **Aman** | `≥ 11 unit` | Hijau | Persediaan mencukupi untuk kebutuhan operasional normal. |
| **Menipis** | `1–10 unit` | Oranye / Kuning | Persediaan mendekati batas minimum dan masuk daftar prioritas pengisian ulang (*restock*). |
| **Habis** | `0 unit` | Merah | Stok kosong di rak penyimpanan dan membutuhkan pengadaan segera. |

---

## Validasi Data

Penambahan barang divalidasi menggunakan **Pydantic** pada backend untuk memastikan data yang diterima sesuai dengan tipe dan ketentuan field yang ditetapkan.

Validasi dilakukan sebelum data baru disimpan ke dalam daftar inventaris. Apabila data tidak memenuhi ketentuan, backend akan mengembalikan respons error sehingga data yang tidak valid tidak diproses.

---

## Daftar Endpoint REST API

| Method | Endpoint | Deskripsi | Status Code |
|---|---|---|---|
| `GET` | `/` | Mengecek status server API dan total item terdaftar. | `200 OK` |
| `GET` | `/barang` | Mengambil seluruh daftar barang inventaris dari memori. | `200 OK` |
| `POST` | `/barang` | Menambahkan item barang baru dengan validasi Pydantic. | `201 Created` |
| `DELETE` | `/barang/{barang_id}` | Menghapus item barang berdasarkan `id`. | `200 OK` / `404 Not Found` |

---

## Fitur Utama Aplikasi

### 1. Ringkasan KPI Real-Time (`computed`)

Menampilkan empat metrik utama yang dihitung langsung dari data backend menggunakan native array methods seperti `.filter()`, `.reduce()`, dan `Set`.

- **Total Barang**
- **Stok Menipis & Habis**
- **Total Kategori**
- **Total Unit Stok**

### 2. Visualisasi Data Berbasis CSS

- Distribusi stok per kategori berdasarkan status ambang batas.
- Kondisi ketersediaan stok per rak utama menggunakan *stacked bar*.
- Matriks kategori vs. lokasi rak untuk menganalisis persebaran barang bermasalah.
- Daftar prioritas pengisian ulang (*restock*) untuk item dengan stok terendah.

### 3. Manajemen Inventaris (CRUD)

- Pencarian instan berdasarkan nama atau kategori barang menggunakan `computed`.
- Filter berdasarkan kategori, lokasi rak, dan status stok.
- Pengurutan alfabetis nama barang dari `A–Z` dan `Z–A` berdasarkan hasil filter.
- Form penambahan item baru melalui `POST /barang` dengan saran kategori dan lokasi otomatis (`<datalist>`).
- Penghapusan item melalui `DELETE /barang/{id}` dengan pembaruan daftar otomatis.

### 4. Penanganan Status Asinkron dan Responsif

- Indikator *loading* selama proses pengambilan data.
- Pesan *error* apabila server tidak dapat dihubungi.
- *Empty state* ketika data atau hasil pencarian tidak ditemukan.
- Tata letak responsif untuk berbagai ukuran perangkat:
  - **Desktop:** `≥ 1024px`
  - **Tablet:** `768px–1023px`
  - **Mobile:** `< 768px`

---