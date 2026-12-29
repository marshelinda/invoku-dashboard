# INVOKU — Inventory Management System

**INVOKU** (*Smart Inventory. Smarter Technology Management.*) adalah aplikasi manajemen inventaris elektronik dan teknologi berbasis **Full-Stack Web** menggunakan **Vue 3 (Composition API)**, **FastAPI (MVC)**, dan **PostgreSQL**. Sistem ini mendukung autentikasi JWT, *Role-Based Access Control* (**Admin** dan **User**), alur pengajuan & persetujuan produk (*request approval workflow*), pencatatan transaksi stok *real-time*, analitik pergerakan stok, ekspor laporan CSV, serta dukungan tema **Dark / Light Mode**.

---

## Live Demo & Dokumentasi

* **Frontend (Vercel):** [https://invoku-dashboard-iota.vercel.app](https://invoku-dashboard-iota.vercel.app)
* **Swagger UI (Local Backend):** [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)

### Akun Uji Coba

| Role | Email | Password | Hak Akses |
| --- | --- | --- | --- |
| **Admin** | `admin@invoku.id` | `admin123` | Kelola produk, kategori, stok IN/OUT, approve/reject/fulfill request, dan export laporan. |
| **User** | `staff@invoku.id` | `staff123` | Jelajahi katalog, ajukan request produk, pantau status request, dan lihat riwayat transaksi. |

*(Pengguna baru juga dapat mendaftar mandiri melalui tab **Create Account** di halaman Login.)*

---

## Arsitektur Sistem & Struktur Proyek

### Diagram Arsitektur

<img width="1416" height="187" alt="image" src="https://github.com/user-attachments/assets/2fcc4e6c-577f-40a4-a276-4521c5a16ef2" />


### Struktur Direktori (MVC)

```text
invoku-dashboard/
├── backend/
│   ├── core/
│   │   ├── config.py          # Konfigurasi environment (.env)
│   │   ├── database.py        # Koneksi engine & session PostgreSQL
│   │   └── security.py        # Hashing password & JWT Bearer authentication
│   ├── models/
│   │   ├── user.py            # Model tabel users
│   │   ├── category.py        # Model tabel categories
│   │   ├── product.py         # Model tabel products
│   │   ├── transaction.py     # Model tabel transactions
│   │   └── request.py         # Model tabel product_requests
│   ├── schemas/
│   │   ├── auth.py            # Validasi Pydantic auth & user
│   │   ├── category.py        # Validasi Pydantic kategori
│   │   ├── product.py         # Validasi Pydantic produk
│   │   ├── transaction.py     # Validasi Pydantic transaksi
│   │   └── request.py         # Validasi Pydantic request produk
│   ├── controllers/
│   │   ├── auth.py            # Endpoint /api/auth
│   │   ├── categories.py      # Endpoint /api/categories
│   │   ├── products.py        # Endpoint /api/products
│   │   ├── transactions.py    # Endpoint /api/transactions
│   │   ├── dashboard.py       # Endpoint /api/dashboard
│   │   └── requests.py        # Endpoint /api/requests
│   └── main.py                # Entry point FastAPI, CORS, & registrasi router
├── frontend/
│   ├── src/
│   │   ├── components/        # LoginView.vue, ProfileModal.vue
│   │   ├── services/          # api.js (Axios + JWT interceptor)
│   │   ├── utils/             # inventoryHelpers.js
│   │   ├── views/
│   │   │   ├── admin/         # Dashboard, Inventory, Categories, Stock, Requests, Reports
│   │   │   └── user/          # Dashboard, Catalog, Requests, History
│   │   ├── App.vue            # State terpusat & navigasi berbasis role
│   │   ├── main.js            # Entry point Vue 3
│   │   └── style.css          # Global CSS variables (Dark & Light Mode)
│   └── package.json
└── README.md

```

---

## Entity Relationship Diagram (ERD)

Seluruh tabel dibuat secara otomatis di PostgreSQL saat server backend dijalankan melalui `Base.metadata.create_all(bind=engine)`.
<img width="1416" height="1333" alt="image" src="https://github.com/user-attachments/assets/a2326508-3227-41ca-9bff-fe5236b5af9b" />

---

## Teknologi yang Digunakan

* **Frontend:** Vue 3 (`<script setup>`, Composition API), Vite, Axios, Lucide Vue Next, Vanilla CSS (CSS Variables, Flexbox, Grid, Media Queries) dengan dukungan **Dark & Light Mode**.
* **Backend:** Python 3.12, FastAPI, Uvicorn, SQLAlchemy ORM, Pydantic v2, JWT Authentication (`Bearer Token`), Password Hashing, CORS Middleware.
* **Database:** PostgreSQL.
* **Deployment:** Vercel (Frontend).

---

## Keamanan & Session Management

* **Validasi Input:** Seluruh request body divalidasi dengan schema **Pydantic v2** (`EmailStr`, `Field(ge=1)`, batas panjang string) di backend serta validasi form di frontend.
* **Autentikasi & Password:** Password disimpan dalam bentuk hash (`password_hash`) di PostgreSQL. Setiap request terproteksi menggunakan **JWT Bearer Token** (`sub` + `role`). Saat user mengubah email melalui `PUT /api/auth/me`, backend otomatis menerbitkan token baru agar sesi tetap valid.
* **Proteksi CSRF & XSS:** Menggunakan token `Authorization: Bearer` (bukan cookie session otomatis) sehingga aman dari CSRF klasik, pembatasan origin melalui CORS Middleware, serta *auto-escaping* template bawaan Vue 3 untuk mencegah XSS.
* **Role-Based Access Control (RBAC):** Endpoint sensitif seperti `approve`, `reject`, dan `fulfill` pada `/api/requests` hanya dapat diakses oleh akun dengan role `admin`.

---

## Daftar Endpoint REST API

### 1. Auth & Profile (`/api/auth`)

| Method | Endpoint | Akses | Deskripsi |
| --- | --- | --- | --- |
| `POST` | `/api/auth/register` | Publik | Registrasi akun user baru ke PostgreSQL. |
| `POST` | `/api/auth/login` | Publik | Login dan mendapatkan JWT `access_token`. |
| `GET` | `/api/auth/me` | Login | Mengambil profil user yang sedang aktif. |
| `PUT` | `/api/auth/me` | Login | Memperbarui username & email (menerbitkan token baru). |
| `PUT` | `/api/auth/password` | Login | Memperbarui password dengan verifikasi password lama. |

### 2. Inventory & Master Data

| Method | Endpoint | Deskripsi |
| --- | --- | --- |
| `GET / POST` | `/api/categories/` | Melihat daftar atau menambah kategori produk. |
| `PUT / DELETE` | `/api/categories/{id}` | Mengubah atau menghapus kategori. |
| `GET / POST` | `/api/products/` | Melihat daftar produk (filter, search, paginasi) atau menambah produk. |
| `PUT / DELETE` | `/api/products/{id}` | Mengubah atau menghapus data produk. |
| `GET / POST` | `/api/transactions/` | Melihat riwayat atau mencatat transaksi Stock In (`IN`) / Out (`OUT`). |
| `PUT / DELETE` | `/api/transactions/{id}` | Mengubah atau menghapus transaksi stok. |

### 3. Dashboard & Analytics (`/api/dashboard`)

| Method | Endpoint | Deskripsi |
| --- | --- | --- |
| `GET` | `/api/dashboard/summary` | Ringkasan KPI, stok menipis, stok habis, dan transaksi terbaru. |
| `GET` | `/api/dashboard/movement` | Data tren pergerakan stok masuk/keluar (`?range=weekly`). |
| `GET` | `/api/dashboard/categories` | Statistik jumlah produk dan stok per kategori. |

### 4. Product Requests (`/api/requests`)

| Method | Endpoint | Akses | Deskripsi |
| --- | --- | --- | --- |
| `GET` | `/api/requests/` | Login | Admin melihat semua request; User hanya melihat miliknya. |
| `POST` | `/api/requests/` | Login | Mengajukan request produk baru. |
| `DELETE` | `/api/requests/{code}` | Login | Membatalkan request berstatus `Pending`. |
| `POST` | `/api/requests/{code}/approve` | Admin | Menyetujui request (validasi stok cukup, stok belum dipotong). |
| `POST` | `/api/requests/{code}/reject` | Admin | Menolak request dengan alasan wajib. |
| `POST` | `/api/requests/{code}/fulfill` | Admin | Mencatat transaksi `OUT`, memotong stok, dan menandai `Completed`. |

---

## Ambang Batas (Threshold) Status Stok

| Status | Rentang Stok | Indikator | Keterangan Operasional |
| --- | --- | --- | --- |
| **In Stock (Aman)** | `≥ 11 unit` | Hijau | Persediaan mencukupi untuk operasional normal. |
| **Low Stock (Menipis)** | `1–10 unit` | Oranye / Kuning | Mendekati batas minimum, masuk prioritas *restock*. |
| **Out of Stock (Habis)** | `0 unit` | Merah | Stok kosong dan tidak dapat diajukan request. |

---

## Panduan Instalasi & Deployment Lokal

### 1. Menjalankan Backend (FastAPI + PostgreSQL)

```bash
cd backend

# Buat dan aktifkan virtual environment (Windows)
python -m venv venv
venv\Scripts\activate

# macOS/Linux:
# source venv/bin/activate

# Install dependency
pip install -r requirements.txt

# Konfigurasi file .env (DATABASE_URL, SECRET_KEY, FRONTEND_ORIGIN)
# Jalankan server lokal
uvicorn main:app --reload

```

* **Base URL API:** [http://127.0.0.1:8000](http://127.0.0.1:8000)
* **Swagger UI:** [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)

### 2. Menjalankan Frontend (Vue 3 + Vite)

```bash
cd frontend

# Install dependency
npm install

# Jalankan development server
npm run dev

```

* **URL Aplikasi Frontend:** `http://localhost:5173`

### 3. Build & Deployment Frontend (Vercel)

1. Push repository ke GitHub.
2. Import repository di dashboard **Vercel**, atur **Root Directory** ke `frontend`.
3. Tambahkan environment variable URL API backend (misal `VITE_API_BASE_URL`).
4. Klik **Deploy** — Vercel akan otomatis menjalankan `npm run build` dan mempublikasikan aplikasi.
