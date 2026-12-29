from datetime import datetime, timedelta, date
from fastapi import APIRouter, Depends, Query
from sqlalchemy import func, cast, Date, case
from sqlalchemy.orm import Session, joinedload

from core.database import get_db
from core.security import get_current_user
from models.product import Product
from models.category import Category
from models.transaction import Transaction

router = APIRouter(prefix="/api/dashboard", tags=["Dashboard"])

LOW_STOCK_THRESHOLD = 50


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
        .filter(Product.stock > 0, Product.stock < LOW_STOCK_THRESHOLD)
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
        .filter(Product.stock > 0, Product.stock < LOW_STOCK_THRESHOLD)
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
                "min_stock": LOW_STOCK_THRESHOLD,
                "location": p.location,
            }
            for p in low_stock_items
        ],
    }


@router.get("/movement")
def get_stock_movement(
    range: str = Query("weekly", pattern="^(daily|weekly|monthly|custom)$"),
    start_date: date | None = None,
    end_date: date | None = None,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    today = datetime.utcnow().date()

    if range == "daily":
        start, end = today, today
    elif range == "monthly":
        start, end = today - timedelta(days=29), today
    elif range == "custom" and start_date and end_date:
        start, end = start_date, end_date
    else:
        start, end = today - timedelta(days=6), today

    rows = (
        db.query(
            cast(Transaction.created_at, Date).label("day"),
            func.sum(case((Transaction.type == "IN", Transaction.quantity), else_=0)).label("stock_in"),
            func.sum(case((Transaction.type == "OUT", Transaction.quantity), else_=0)).label("stock_out"),
        )
        .filter(
            cast(Transaction.created_at, Date) >= start,
            cast(Transaction.created_at, Date) <= end,
        )
        .group_by(cast(Transaction.created_at, Date))
        .order_by(cast(Transaction.created_at, Date).asc())
        .all()
    )

    if not rows:
        return {"labels": [], "inData": [], "outData": [], "hasData": False}

    by_day = {r.day: (int(r.stock_in or 0), int(r.stock_out or 0)) for r in rows}
    labels, in_data, out_data = [], [], []
    cur = start
    while cur <= end:
        labels.append(cur.strftime("%d %b"))
        s_in, s_out = by_day.get(cur, (0, 0))
        in_data.append(s_in)
        out_data.append(s_out)
        cur += timedelta(days=1)

    return {"labels": labels, "inData": in_data, "outData": out_data, "hasData": True}


@router.get("/categories")
def get_category_distribution(
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    rows = (
        db.query(
            Category.id,
            Category.code,
            Category.name,
            Category.description,
            func.count(Product.id).label("product_count"),
            func.coalesce(func.sum(Product.stock), 0).label("total_stock"),
        )
        .outerjoin(Product, Product.category_id == Category.id)
        .group_by(Category.id)
        .order_by(Category.name.asc())
        .all()
    )

    total_products = sum(int(r.product_count or 0) for r in rows) or 1
    return [
        {
            "id": r.id,
            "code": r.code,
            "name": r.name,
            "description": r.description or "",
            "product_count": int(r.product_count or 0),
            "total_stock": int(r.total_stock or 0),
            "percentage": round((int(r.product_count or 0) / total_products) * 100, 1),
        }
        for r in rows
    ]