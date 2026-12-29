from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import or_
from typing import Optional

from core.database import get_db
from core.security import get_current_user, require_admin
from models.product import Product
from models.category import Category
from schemas.product import ProductCreate, ProductUpdate, ProductResponse

router = APIRouter(prefix="/api/products", tags=["Products"])

LOW_STOCK_THRESHOLD = 50


def _generate_next_sku(db: Session, category_id: int) -> str:
    cat = db.query(Category).filter(Category.id == category_id).first()
    prefix = (cat.code if cat and cat.code else "PRD").upper()

    existing_skus = (
        db.query(Product.sku)
        .filter(Product.sku.like(f"{prefix}-%"))
        .all()
    )
    max_num = 0
    for (sku,) in existing_skus:
        parts = sku.split("-")
        if parts and parts[-1].isdigit():
            max_num = max(max_num, int(parts[-1]))

    next_sku = f"{prefix}-{max_num + 1:04d}"
    while db.query(Product).filter(Product.sku == next_sku).first():
        max_num += 1
        next_sku = f"{prefix}-{max_num + 1:04d}"

    return next_sku


@router.get("/")
def list_products(
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
    search: Optional[str] = None,
    category_id: Optional[int] = None,
    status: Optional[str] = None,  # 'in_stock' | 'low_stock' | 'out_of_stock' | 'all'
    low_stock_only: bool = False,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    query = db.query(Product).options(joinedload(Product.category))

    if search:
        pattern = f"%{search.strip()}%"
        query = query.filter(
            or_(
                Product.name.ilike(pattern),
                Product.sku.ilike(pattern),
                Product.location.ilike(pattern),
            )
        )

    if category_id:
        query = query.filter(Product.category_id == category_id)

    if status == "out_of_stock":
        query = query.filter(Product.stock == 0)
    elif status == "low_stock" or low_stock_only:
        query = query.filter(Product.stock > 0, Product.stock < LOW_STOCK_THRESHOLD)
    elif status == "in_stock":
        query = query.filter(Product.stock >= LOW_STOCK_THRESHOLD)

    total = query.count()
    items = (
        query.order_by(Product.updated_at.desc(), Product.id.desc())
        .offset((page - 1) * limit)
        .limit(limit)
        .all()
    )

    return {
        "items": [ProductResponse.model_validate(item) for item in items],
        "total": total,
        "page": page,
        "limit": limit,
        "total_pages": (total + limit - 1) // limit if total else 1,
    }


@router.get("/{product_id}", response_model=ProductResponse)
def get_product(
    product_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    product = (
        db.query(Product)
        .options(joinedload(Product.category))
        .filter(Product.id == product_id)
        .first()
    )
    if not product:
        raise HTTPException(status_code=404, detail="Produk tidak ditemukan.")
    return product


@router.post("/", response_model=ProductResponse, status_code=status.HTTP_201_CREATED)
def create_product(
    payload: ProductCreate,
    db: Session = Depends(get_db),
    admin=Depends(require_admin),
):
    if not db.query(Category).filter(Category.id == payload.category_id).first():
        raise HTTPException(status_code=404, detail="Kategori tidak ditemukan.")

    data = payload.model_dump()
    # Selalu generate SKU otomatis yang urut & belum terpakai dari database
    data["sku"] = _generate_next_sku(db, payload.category_id)

    product = Product(**data)
    db.add(product)
    db.commit()
    db.refresh(product)
    return product


@router.put("/{product_id}", response_model=ProductResponse)
def update_product(
    product_id: int,
    payload: ProductUpdate,
    db: Session = Depends(get_db),
    admin=Depends(require_admin),
):
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Produk tidak ditemukan.")

    data = payload.model_dump(exclude_unset=True)
    if "sku" in data and data["sku"]:
        data["sku"] = data["sku"].upper()
        existing = (
            db.query(Product)
            .filter(Product.sku == data["sku"], Product.id != product_id)
            .first()
        )
        if existing:
            raise HTTPException(status_code=400, detail="SKU produk sudah digunakan.")

    for key, value in data.items():
        setattr(product, key, value)

    db.commit()
    db.refresh(product)
    return product


@router.delete("/{product_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_product(
    product_id: int,
    db: Session = Depends(get_db),
    admin=Depends(require_admin),
):
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Produk tidak ditemukan.")

    db.delete(product)
    db.commit()
    return None