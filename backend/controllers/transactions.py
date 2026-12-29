from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session, joinedload

from core.database import get_db
from core.security import get_current_user
from models.transaction import Transaction
from models.product import Product
from models.user import User
from schemas.transaction import TransactionCreate, TransactionResponse

router = APIRouter(prefix="/api/transactions", tags=["Transactions"])


@router.get("/")
def list_transactions(
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
    type: str | None = Query(None, pattern="^(IN|OUT)$"),
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    query = db.query(Transaction).options(
        joinedload(Transaction.product),
        joinedload(Transaction.user),
    )

    if type:
        query = query.filter(Transaction.type == type)

    total = query.count()
    items = (
        query.order_by(Transaction.created_at.desc(), Transaction.id.desc())
        .offset((page - 1) * limit)
        .limit(limit)
        .all()
    )

    results = [
        TransactionResponse(
            id=t.id,
            product_id=t.product_id,
            user_id=t.user_id,
            type=t.type,
            quantity=t.quantity,
            note=t.note,
            created_at=t.created_at,
            product_name=t.product.name if t.product else None,
            product_sku=t.product.sku if t.product else None,
            username=t.user.username if t.user else None,
        )
        for t in items
    ]

    return {
        "items": results,
        "total": total,
        "page": page,
        "limit": limit,
        "total_pages": (total + limit - 1) // limit if total else 1,
    }


@router.post("/", response_model=TransactionResponse, status_code=status.HTTP_201_CREATED)
def create_transaction(
    payload: TransactionCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    product = db.query(Product).filter(Product.id == payload.product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Produk tidak ditemukan.")

    if payload.type == "OUT" and product.stock < payload.quantity:
        raise HTTPException(
            status_code=400,
            detail=f"Stok tidak mencukupi. Stok tersedia: {product.stock} {product.unit}.",
        )

    # Update stok produk secara otomatis
    if payload.type == "IN":
        product.stock += payload.quantity
    else:
        product.stock -= payload.quantity

    tx = Transaction(
        product_id=payload.product_id,
        user_id=current_user.id,
        type=payload.type,
        quantity=payload.quantity,
        note=payload.note,
    )
    db.add(tx)
    db.commit()
    db.refresh(tx)

    return TransactionResponse(
        id=tx.id,
        product_id=tx.product_id,
        user_id=tx.user_id,
        type=tx.type,
        quantity=tx.quantity,
        note=tx.note,
        created_at=tx.created_at,
        product_name=product.name,
        product_sku=product.sku,
        username=current_user.username,
    )