from datetime import date
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from core.database import get_db
from core.security import get_current_user
from models.request import ProductRequest
from models.product import Product
from models.transaction import Transaction
from schemas.request import RequestCreate, RequestReject

router = APIRouter(prefix="/api/requests", tags=["Requests"])


def _serialize(r: ProductRequest):
    return {
        "id": r.request_code,  # cocok dengan format REQ-1001 di frontend
        "db_id": r.id,
        "user_id": r.user_id,
        "user": r.username,
        "product_id": r.product_id,
        "product_name": r.product_name,
        "sku": r.sku,
        "category": r.category or "-",
        "quantity": r.quantity,
        "note": r.note or "",
        "date": r.created_at.strftime("%Y-%m-%d") if r.created_at else str(date.today()),
        "status": r.status,
        "rejection_reason": r.rejection_reason,
        "fulfilled_tx_id": r.fulfilled_tx_id,
        "history": r.history or [],
    }


@router.get("/")
def list_requests(
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    query = db.query(ProductRequest)
    if current_user.role != "admin":
        query = query.filter(ProductRequest.user_id == current_user.id)
    items = query.order_by(ProductRequest.id.desc()).all()
    return [_serialize(r) for r in items]


@router.post("/")
def create_request(
    payload: RequestCreate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    product = db.query(Product).filter(Product.id == payload.product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found.")
    if product.stock <= 0:
        raise HTTPException(status_code=400, detail="This product is currently out of stock.")
    if payload.quantity > product.stock:
        raise HTTPException(
            status_code=400,
            detail=f"Quantity cannot exceed available stock ({product.stock}).",
        )

    last_req = db.query(ProductRequest).order_by(ProductRequest.id.desc()).first()
    next_num = 1001 + (last_req.id if last_req else 0)
    code = f"REQ-{next_num}"
    today = str(date.today())

    new_req = ProductRequest(
        request_code=code,
        user_id=current_user.id,
        username=current_user.username,
        product_id=product.id,
        product_name=product.name,
        sku=product.sku,
        category=product.category.name if getattr(product, "category", None) else "-",
        quantity=payload.quantity,
        note=(payload.note or "").strip(),
        status="Pending",
        history=[
            {
                "status": "Pending",
                "date": today,
                "note": "Request submitted and waiting for Admin approval.",
            }
        ],
    )
    db.add(new_req)
    db.commit()
    db.refresh(new_req)
    return _serialize(new_req)


@router.delete("/{request_code}")
def cancel_request(
    request_code: str,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    req = db.query(ProductRequest).filter(ProductRequest.request_code == request_code).first()
    if not req:
        raise HTTPException(status_code=404, detail="Request not found.")
    if current_user.role != "admin" and req.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized.")
    if req.status != "Pending":
        raise HTTPException(status_code=400, detail="Only pending requests can be cancelled.")

    db.delete(req)
    db.commit()
    return {"message": f"Request {request_code} cancelled."}


@router.post("/{request_code}/approve")
def approve_request(
    request_code: str,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    if current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Only Admin can approve requests.")

    req = db.query(ProductRequest).filter(ProductRequest.request_code == request_code).first()
    if not req:
        raise HTTPException(status_code=404, detail="Request not found.")
    if req.status != "Pending":
        raise HTTPException(status_code=400, detail="Only pending requests can be approved.")

    product = db.query(Product).filter(Product.id == req.product_id).first()
    if not product or req.quantity > product.stock:
        available = product.stock if product else 0
        raise HTTPException(
            status_code=400,
            detail=f"Cannot approve: Requested quantity ({req.quantity}) exceeds available stock ({available}).",
        )

    history = list(req.history or [])
    history.append(
        {
            "status": "Approved",
            "date": str(date.today()),
            "note": f"Approved by Admin ({current_user.username}). Ready for stock fulfillment.",
        }
    )
    req.status = "Approved"
    req.history = history
    db.commit()
    db.refresh(req)
    return _serialize(req)


@router.post("/{request_code}/reject")
def reject_request(
    request_code: str,
    payload: RequestReject,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    if current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Only Admin can reject requests.")

    req = db.query(ProductRequest).filter(ProductRequest.request_code == request_code).first()
    if not req:
        raise HTTPException(status_code=404, detail="Request not found.")
    if req.status != "Pending":
        raise HTTPException(status_code=400, detail="Only pending requests can be rejected.")

    reason = payload.reason.strip()
    if not reason:
        raise HTTPException(status_code=400, detail="Rejection reason is required.")

    history = list(req.history or [])
    history.append(
        {
            "status": "Rejected",
            "date": str(date.today()),
            "note": f"Rejected by Admin: {reason}",
        }
    )
    req.status = "Rejected"
    req.rejection_reason = reason
    req.history = history
    db.commit()
    db.refresh(req)
    return _serialize(req)


@router.post("/{request_code}/fulfill")
def fulfill_request(
    request_code: str,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    if current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Only Admin can fulfill requests.")

    req = db.query(ProductRequest).filter(ProductRequest.request_code == request_code).first()
    if not req:
        raise HTTPException(status_code=404, detail="Request not found.")
    if req.status != "Approved":
        raise HTTPException(status_code=400, detail="Only approved requests can be fulfilled.")
    if req.fulfilled_tx_id:
        raise HTTPException(status_code=400, detail="This request has already been fulfilled.")

    product = db.query(Product).filter(Product.id == req.product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found in current inventory.")
    if req.quantity > product.stock:
        raise HTTPException(
            status_code=400,
            detail=f"Cannot fulfill: Requested quantity ({req.quantity}) exceeds available stock ({product.stock}).",
        )

    # 1. Buat transaksi Stock Out
    tx = Transaction(
        product_id=product.id,
        type="OUT",
        quantity=req.quantity,
        note=f"Fulfilled request {req.request_code} for {req.username}",
    )
    db.add(tx)

    # 2. Kurangi stok produk
    product.stock -= req.quantity
    db.flush()

    # 3. Update status request jadi Completed & tautkan ke transaksi
    history = list(req.history or [])
    history.append(
        {
            "status": "Completed",
            "date": str(date.today()),
            "note": f"Fulfilled via Stock Out transaction TRX-{str(tx.id).zfill(4)}.",
        }
    )
    req.status = "Completed"
    req.fulfilled_tx_id = tx.id
    req.history = history

    db.commit()
    db.refresh(req)
    return _serialize(req)