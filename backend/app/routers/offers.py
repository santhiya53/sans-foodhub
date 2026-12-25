"""Offers and coupon validation routes."""

from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Coupon, User
from app.routers.cart import build_cart_summary
from app.schemas import CouponOut, CouponValidateRequest, CouponValidateResponse
from app.security import get_current_user

router = APIRouter(prefix="/api/offers", tags=["Offers"])


def evaluate_coupon(db: Session, code: str, subtotal: float) -> tuple[Coupon, float]:
    """Validate a coupon code against subtotal and return (coupon, discount_amount)."""
    clean_code = code.strip().upper()
    coupon = db.query(Coupon).filter(Coupon.code == clean_code, Coupon.is_active.is_(True)).first()
    if not coupon:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid or inactive coupon code.",
        )

    if coupon.expires_at:
        exp = coupon.expires_at
        if exp.tzinfo is None:
            exp = exp.replace(tzinfo=timezone.utc)
        if exp < datetime.now(timezone.utc):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="This coupon has expired.",
            )

    min_amount = float(coupon.min_order_amount)
    if subtotal < min_amount:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Minimum order of ₹{min_amount:.0f} required for {coupon.code}.",
        )

    discount_amount = round((subtotal * coupon.discount_percent) / 100.0, 2)
    return coupon, discount_amount


@router.get("", response_model=list[CouponOut])
def list_offers(db: Session = Depends(get_db)):
    """Return all active promotional coupons."""
    return (
        db.query(Coupon)
        .filter(Coupon.is_active.is_(True))
        .order_by(Coupon.id.asc())
        .all()
    )


@router.post("/validate", response_model=CouponValidateResponse)
def validate_coupon(
    payload: CouponValidateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Preview coupon discount against the current user's cart on the server."""
    cart = build_cart_summary(db, current_user.id)
    if cart.subtotal <= 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Your cart is empty.",
        )

    coupon, discount_amount = evaluate_coupon(db, payload.code, cart.subtotal)
    final_total = round(max(cart.subtotal - discount_amount, 0.0), 2)

    return CouponValidateResponse(
        valid=True,
        code=coupon.code,
        discount_percent=coupon.discount_percent,
        discount_amount=discount_amount,
        final_total=final_total,
        message=f"Coupon {coupon.code} applied! You save ₹{discount_amount:.2f}.",
    )
