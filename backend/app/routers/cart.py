"""Persistent shopping cart routes (authenticated users only)."""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session, joinedload

from app.database import get_db
from app.models import CartItem, FoodItem, User
from app.schemas import CartAddRequest, CartItemOut, CartSummaryOut, CartUpdateRequest
from app.security import get_current_user

router = APIRouter(prefix="/api/cart", tags=["Cart"])


def build_cart_summary(db: Session, user_id: int) -> CartSummaryOut:
    """Fetch user's cart items and compute totals on the server."""
    rows = (
        db.query(CartItem)
        .options(joinedload(CartItem.food_item).joinedload(FoodItem.category))
        .filter(CartItem.user_id == user_id)
        .order_by(CartItem.id.asc())
        .all()
    )

    items: list[CartItemOut] = []
    subtotal = 0.0
    total_items = 0

    for row in rows:
        price = float(row.food_item.price)
        line_total = round(price * row.quantity, 2)
        subtotal += line_total
        total_items += row.quantity
        items.append(
            CartItemOut(
                id=row.id,
                food_item_id=row.food_item_id,
                quantity=row.quantity,
                food_item=row.food_item,
                line_total=line_total,
            )
        )

    return CartSummaryOut(
        items=items,
        total_items=total_items,
        subtotal=round(subtotal, 2),
    )


@router.get("", response_model=CartSummaryOut)
def get_cart(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Return the current user's cart with server-calculated subtotal."""
    return build_cart_summary(db, current_user.id)


@router.post("", response_model=CartSummaryOut, status_code=status.HTTP_201_CREATED)
def add_to_cart(
    payload: CartAddRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Add an item to the cart or increment its quantity."""
    food_item = db.query(FoodItem).filter(FoodItem.id == payload.food_item_id).first()
    if not food_item:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Food item not found.")
    if not food_item.is_available:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"{food_item.name} is currently out of stock.",
        )

    existing = (
        db.query(CartItem)
        .filter(CartItem.user_id == current_user.id, CartItem.food_item_id == payload.food_item_id)
        .first()
    )
    if existing:
        new_qty = min(existing.quantity + payload.quantity, 20)
        existing.quantity = new_qty
    else:
        db.add(
            CartItem(
                user_id=current_user.id,
                food_item_id=payload.food_item_id,
                quantity=payload.quantity,
            )
        )

    db.commit()
    return build_cart_summary(db, current_user.id)


@router.put("/{cart_item_id}", response_model=CartSummaryOut)
def update_cart_item(
    cart_item_id: int,
    payload: CartUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Update quantity of a specific cart item owned by the current user."""
    cart_item = (
        db.query(CartItem)
        .filter(CartItem.id == cart_item_id, CartItem.user_id == current_user.id)
        .first()
    )
    if not cart_item:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Cart item not found.")

    cart_item.quantity = payload.quantity
    db.commit()
    return build_cart_summary(db, current_user.id)


@router.delete("/{cart_item_id}", response_model=CartSummaryOut)
def remove_cart_item(
    cart_item_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Remove an item from the current user's cart."""
    cart_item = (
        db.query(CartItem)
        .filter(CartItem.id == cart_item_id, CartItem.user_id == current_user.id)
        .first()
    )
    if not cart_item:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Cart item not found.")

    db.delete(cart_item)
    db.commit()
    return build_cart_summary(db, current_user.id)
