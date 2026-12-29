from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import func

from core.database import get_db
from core.security import get_current_user
from models.product import Product
from models.category import Category
from models.transaction import Transaction

router = APIRouter(prefix="/api/dashboard", tags=["Dashboard"])


@router.get("/summary")
def get_dashboard_summary(
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    total_products = db.query(func.count(Product.id)).scalar() or 0
    total_categories = db.query(func.count(Category.id)).scalar() or 0
    total_stock = db.query(func.coalesce(func.sum(Product.stock), 0)).scalar() or 0
    total_asset_value = (
        db.query(func.coalesce(func.sum(Product.stock * Product.price), 0)).scalar() or 0
    )
    low_stock_count = (
        db.query(func.count(Product.id))
        .filter(Product.stock <= Product.min_stock)
        .scalar()
        or 0
    )
    total_transactions = db.query(func.count(Transaction.id)).scalar() or 0

    recent_transactions = (
        db.query(Transaction)
        .options(joinedload(Transaction.product), joinedload(Transaction.user))
        .order_by(Transaction.created_at.desc(), Transaction.id.desc())
        .limit(8)
        .all()
    )

    low_stock_items = (
        db.query(Product)
        .options(joinedload(Product.category))
        .filter(Product.stock <= Product.min_stock)
        .order_by(Product.stock.asc())
        .limit(10)
        .all()
    )

    return {
        "stats": {
            "total_products": total_products,
            "total_categories": total_categories,
            "total_stock": int(total_stock),
            "total_asset_value": float(total_asset_value),
            "low_stock_count": low_stock_count,
            "total_transactions": total_transactions,
        },
        "recent_transactions": [
            {
                "id": t.id,
                "type": t.type,
                "quantity": t.quantity,
                "note": t.note,
                "created_at": t.created_at,
                "product_name": t.product.name if t.product else "-",
                "product_sku": t.product.sku if t.product else "-",
                "username": t.user.username if t.user else "-",
            }
            for t in recent_transactions
        ],
        "low_stock_items": [
            {
                "id": p.id,
                "sku": p.sku,
                "name": p.name,
                "category": p.category.name if p.category else "-",
                "stock": p.stock,
                "min_stock": p.min_stock,
                "location": p.location,
            }
            for p in low_stock_items
        ],
    }