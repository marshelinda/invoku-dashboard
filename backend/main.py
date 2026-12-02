
import json
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field


# Initialize FastAPI
app = FastAPI(
    title="INVOKU API",
    description="API for INVOKU Inventory Management Dashboard",
    version="1.0.0"
)


# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Define data model
class BarangCreate(BaseModel):
    nama: str
    kategori: str
    jumlah_stok: int = Field(ge=0)
    lokasi_gudang: str


class Barang(BarangCreate):
    id: int


# Load initial inventory data from JSON
DATA_FILE = Path(__file__).parent / "data" / "barang.json"

with open(DATA_FILE, "r", encoding="utf-8") as file:
    barang_db = json.load(file)


# GET: Retrieve all inventory items
@app.get("/barang", response_model=list[Barang])
def get_barang():
    return barang_db


# POST: Add a new inventory item
@app.post("/barang", response_model=Barang, status_code=201)
def create_barang(data: BarangCreate):
    new_id = max((item["id"] for item in barang_db), default=0) + 1

    new_barang = {
        "id": new_id,
        **data.model_dump()
    }

    barang_db.append(new_barang)
    return new_barang


# DELETE: Remove an inventory item
@app.delete("/barang/{barang_id}")
def delete_barang(barang_id: int):
    for index, item in enumerate(barang_db):
        if item["id"] == barang_id:
            deleted_barang = barang_db.pop(index)
            return {
                "message": "Barang berhasil dihapus",
                "data": deleted_barang
            }

    raise HTTPException(
        status_code=404,
        detail="Barang tidak ditemukan"
    )


# Root endpoint
@app.get("/")
def root():
    return {"message": "Welcome to INVOKU API"}
