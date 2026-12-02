
# INVOKU – Inventory Management Dashboard

INVOKU is a web-based inventory management dashboard designed to help users monitor, organize, and manage inventory data efficiently.

## Features

- Dashboard with inventory statistics and visualizations.
- Inventory management with Add and Delete functionality.
- Search inventory by item name or category.
- Filter inventory by category and stock status.
- Sort inventory alphabetically (A–Z and Z–A).
- Category overview with stock distribution.
- Stock condition indicators.
- Responsive interface for desktop, tablet, and mobile devices.

## Technologies

### Frontend
- Vue 3
- Vite
- JavaScript
- HTML and CSS
- Fetch API

### Backend
- Python
- FastAPI
- Pydantic

## Project Structure

```text
invoku-dashboard/
├── backend/
│   ├── data/
│   │   └── barang.json
│   ├── main.py
│   └── requirements.txt
│
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   ├── composables/
│   │   ├── views/
│   │   ├── App.vue
│   │   ├── main.js
│   │   └── style.css
│   └── package.json
│
└── README.md
```

## Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/marshelinda/invoku-dashboard.git
cd invoku-dashboard
```

### 2. Run the Backend

Open a terminal in the project root:

```bash
cd backend
python -m venv venv
```

Activate the virtual environment on Windows:

```powershell
.\venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
python -m pip install -r requirements.txt
```

Start the FastAPI server:

```bash
python -m uvicorn main:app --reload
```

Backend URL: `http://localhost:8000`

API documentation: `http://localhost:8000/docs`

### 3. Run the Frontend

Open another terminal:

```bash
cd frontend
npm install
npm run dev
```

Frontend URL: `http://localhost:5173`

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/barang` | Retrieve all inventory items |
| POST | `/barang` | Add a new inventory item |
| DELETE | `/barang/{barang_id}` | Delete an inventory item |

## Stock Status Rules

Inventory stock is categorized into three conditions:

| Stock Quantity | Status |
|---|---|
| 0 | Out of Stock |
| 1–10 | Low Stock |
| 11 or more | Healthy Stock |

The stock threshold is used to identify items that require restocking.

## Data Storage

Inventory records are initially loaded from `backend/data/barang.json`.

The backend currently uses an in-memory Python list to manage inventory data. Changes made through the API are temporary and will reset when the backend server restarts.

## Author

**Marshelinda Rukmana**

Information Systems Technology Student
