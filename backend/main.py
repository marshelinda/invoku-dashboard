import json
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field


app = FastAPI(
    title="INVOKU API",
    description="REST API untuk Manajemen Inventaris Gudang INVOKU",
    version="1.0.0"
)

# Mengizinkan akses dari localhost maupun 127.0.0.1 (Vite dev server)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Skema Pydantic dengan validasi field wajib & tipe data
class BarangCreate(BaseModel):
    nama: str = Field(..., min_length=2, description="Nama barang inventaris")
    kategori: str = Field(..., min_length=2, description="Kategori barang")
    jumlah_stok: int = Field(..., ge=0, description="Jumlah unit stok (minimal 0)")
    lokasi_gudang: str = Field(..., min_length=2, description="Lokasi rak penyimpanan")


class Barang(BarangCreate):
    id: int


# Load 35 data seed awal ke dalam list Python (in-memory)
DATA_FILE = Path(__file__).resolve().parent / "data" / "seed_barang.json"

with open(DATA_FILE, "r", encoding="utf-8") as file:
    barang_db: list[dict] = json.load(file)


@app.get("/", tags=["Root"])
def root():
    return {"message": "Welcome to INVOKU API", "total_items": len(barang_db)}


@app.get("/barang", response_model=list[Barang], tags=["Inventaris"])
def get_barang():
    """Mengambil seluruh daftar barang inventaris dari memori."""
    return barang_db


@app.post("/barang", response_model=Barang, status_code=201, tags=["Inventaris"])
def create_barang(data: BarangCreate):
    """Menambahkan item barang baru ke dalam daftar inventaris."""
    new_id = max((item["id"] for item in barang_db), default=0) + 1
    new_barang = {
        "id": new_id,
        "nama": data.nama.strip(),
        "kategori": data.kategori.strip(),
        "jumlah_stok": data.jumlah_stok,
        "lokasi_gudang": data.lokasi_gudang.strip(),
    }
    barang_db.append(new_barang)
    return new_barang


@app.delete("/barang/{barang_id}", tags=["Inventaris"])
def delete_barang(barang_id: int):
    """Menghapus item barang berdasarkan ID."""
    for index, item in enumerate(barang_db):
        if item["id"] == barang_id:
            deleted_barang = barang_db.pop(index)
            return {
                "message": "Barang berhasil dihapus",
                "data": deleted_barang
            }

    raise HTTPException(
        status_code=404,
        detail=f"Barang dengan ID {barang_id} tidak ditemukan"
    )
    
# Update CORS di backend/main.py
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)