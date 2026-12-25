"""Order placement, history, and cancellation routes (user-isolated)."""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session, joinedload

from app.database import get_db
from app.models import CartItem, FoodItem, Order, OrderItem, User
from app.routers.offers import evaluate_coupon
from app.schemas import OrderCreateRequest, OrderOut
from app.security import get_current_user

router = APIRouter(prefix="/api/orders", tags=["Orders"])


@router.post("", response_model=OrderOut, status_code=status.HTTP_201_CREATED)
def place_order(
    payload: OrderCreateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Create an order from the user's cart with all totals calculated on the server."""
    cart_rows = (
        db.query(CartItem)
        .options(joinedload(CartItem.food_item))
        .filter(CartItem.user_id == current_user.id)
        .all()
    )
    if not cart_rows:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot place an order with an empty cart.",
        )

    subtotal = 0.0
    order_items_to_create: list[OrderItem] = []

    for row in cart_rows:
        food: FoodItem = row.food_item
        if not food or not food.is_available:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"{food.name if food else 'An item'} is currently out of stock.",
            )
        unit_price = float(food.price)
        subtotal += unit_price * row.quantity
        order_items_to_create.append(
            OrderItem(
                food_item_id=food.id,
                item_name=food.name,
                unit_price=unit_price,
                quantity=row.quantity,
            )
        )

    subtotal = round(subtotal, 2)
    discount_amount = 0.0
    applied_code = None

    if payload.coupon_code and payload.coupon_code.strip():
        coupon, discount_amount = evaluate_coupon(db, payload.coupon_code, subtotal)
        applied_code = coupon.code

    total_amount = round(max(subtotal - discount_amount, 0.0), 2)
    payment_status = "Paid (Dummy)" if payload.payment_method == "dummy_online" else "Pending (COD)"

    order = Order(
        user_id=current_user.id,
        subtotal=subtotal,
        discount_amount=discount_amount,
        total_amount=total_amount,
        coupon_code=applied_code,
        payment_method=payload.payment_method,
        payment_status=payment_status,
        status="Placed",
        delivery_address=payload.delivery_address.strip(),
        phone=payload.phone.strip(),
        items=order_items_to_create,
    )
    db.add(order)

    # Clear user's cart after order is created
    db.query(CartItem).filter(CartItem.user_id == current_user.id).delete()
    db.commit()
    db.refresh(order)

    return (
        db.query(Order)
        .options(joinedload(Order.items))
        .filter(Order.id == order.id)
        .first()
    )


@router.get("", response_model=list[OrderOut])
def list_my_orders(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Return only the authenticated user's orders, newest first."""
    return (
        db.query(Order)
        .options(joinedload(Order.items))
        .filter(Order.user_id == current_user.id)
        .order_by(Order.created_at.desc())
        .all()
    )


@router.get("/{order_id}", response_model=OrderOut)
def get_my_order(
    order_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Return a single order if it belongs to the authenticated user."""
    order = (
        db.query(Order)
        .options(joinedload(Order.items))
        .filter(Order.id == order_id, Order.user_id == current_user.id)
        .first()
    )
    if not order:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Order not found.")
    return order


@router.patch("/{order_id}/cancel", response_model=OrderOut)
def cancel_my_order(
    order_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Allow a user to cancel their own order only while its status is Placed."""
    order = (
        db.query(Order)
        .options(joinedload(Order.items))
        .filter(Order.id == order_id, Order.user_id == current_user.id)
        .first()
    )
    if not order:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Order not found.")
    if order.status != "Placed":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Cannot cancel order once it is '{order.status}'.",
        )

    order.status = "Cancelled"
    db.commit()
    db.refresh(order)
    return order
