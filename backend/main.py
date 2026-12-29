from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from core.config import settings
from core.database import engine, Base
from models import user, category, product, transaction, request  # noqa: F401
from controllers import auth, categories, products, transactions, dashboard, requests

# Pastikan semua tabel sudah terbuat di PostgreSQL saat server start
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="INVOKU API",
    description="Electronics & Technology Inventory Management System",
    version="2.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.FRONTEND_ORIGIN, "http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(categories.router)
app.include_router(products.router)
app.include_router(transactions.router)
app.include_router(dashboard.router)
app.include_router(requests.router)


@app.get("/")
def root():
    return {
        "app": "INVOKU API",
        "tagline": "Smart Inventory. Smarter Technology Management.",
        "status": "running",
        "docs": "/docs",
    }