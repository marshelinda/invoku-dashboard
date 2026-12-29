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


@router.put("/{tx_id}", response_model=TransactionResponse)
def update_transaction(
    tx_id: int,
    payload: TransactionCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    tx = db.query(Transaction).filter(Transaction.id == tx_id).first()
    if not tx:
        raise HTTPException(status_code=404, detail="Transaksi tidak ditemukan.")

    # Kembalikan stok dari transaksi lama
    old_product = db.query(Product).filter(Product.id == tx.product_id).first()
    if old_product:
        if tx.type == "IN":
            old_product.stock = max(0, old_product.stock - tx.quantity)
        else:
            old_product.stock += tx.quantity

    # Terapkan stok dari transaksi baru
    new_product = db.query(Product).filter(Product.id == payload.product_id).first()
    if not new_product:
        raise HTTPException(status_code=404, detail="Produk tidak ditemukan.")

    if payload.type == "OUT" and new_product.stock < payload.quantity:
        raise HTTPException(
            status_code=400,
            detail=f"Stok tidak mencukupi. Stok tersedia: {new_product.stock} {new_product.unit}.",
        )

    if payload.type == "IN":
        new_product.stock += payload.quantity
    else:
        new_product.stock -= payload.quantity

    tx.product_id = payload.product_id
    tx.type = payload.type
    tx.quantity = payload.quantity
    tx.note = payload.note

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
        product_name=new_product.name,
        product_sku=new_product.sku,
        username=current_user.username,
    )


@router.delete("/{tx_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_transaction(
    tx_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    tx = db.query(Transaction).filter(Transaction.id == tx_id).first()
    if not tx:
        raise HTTPException(status_code=404, detail="Transaksi tidak ditemukan.")

    product = db.query(Product).filter(Product.id == tx.product_id).first()
    if product:
        if tx.type == "IN":
            product.stock = max(0, product.stock - tx.quantity)
        else:
            product.stock += tx.quantity

    db.delete(tx)
    db.commit()
    return None