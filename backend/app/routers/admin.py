"""Admin-only routes: dashboard analytics, menu CRUD + image upload, and order management."""

from typing import Optional

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile, status
from sqlalchemy import func
from sqlalchemy.orm import Session, joinedload

from app.database import get_db
from app.models import Category, FoodItem, Order, OrderItem, User
from app.schemas import (
    AdminDashboardOut,
    FoodItemOut,
    OrderOut,
    OrderStatusUpdateRequest,
    TopSellingItemOut,
)
from app.security import require_admin
from app.storage import upload_food_image

router = APIRouter(prefix="/api/admin", tags=["Admin"])


@router.get("/dashboard", response_model=AdminDashboardOut)
def get_dashboard(
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    """Return total orders, revenue (excluding cancelled), pending count, and top-selling items."""
    total_orders = db.query(func.count(Order.id)).scalar() or 0
    total_revenue = (
        db.query(func.coalesce(func.sum(Order.total_amount), 0))
        .filter(Order.status != "Cancelled")
        .scalar()
        or 0
    )
    pending_orders = (
        db.query(func.count(Order.id))
        .filter(Order.status.in_(["Placed", "Preparing", "Out for delivery"]))
        .scalar()
        or 0
    )
    total_menu_items = db.query(func.count(FoodItem.id)).scalar() or 0

    top_rows = (
        db.query(
            OrderItem.item_name,
            func.sum(OrderItem.quantity).label("total_qty"),
            func.sum(OrderItem.unit_price * OrderItem.quantity).label("total_rev"),
        )
        .join(Order, Order.id == OrderItem.order_id)
        .filter(Order.status != "Cancelled")
        .group_by(OrderItem.item_name)
        .order_by(func.sum(OrderItem.quantity).desc())
        .limit(5)
        .all()
    )

    top_selling = [
        TopSellingItemOut(
            item_name=row.item_name,
            total_quantity=int(row.total_qty or 0),
            total_revenue=round(float(row.total_rev or 0), 2),
        )
        for row in top_rows
    ]

    return AdminDashboardOut(
        total_orders=int(total_orders),
        total_revenue=round(float(total_revenue), 2),
        pending_orders=int(pending_orders),
        total_menu_items=int(total_menu_items),
        top_selling_items=top_selling,
    )


@router.post("/menu", response_model=FoodItemOut, status_code=status.HTTP_201_CREATED)
async def create_food_item(
    name: str = Form(..., min_length=2, max_length=120),
    description: str = Form(default=""),
    price: float = Form(..., gt=0),
    category_id: int = Form(..., gt=0),
    is_available: bool = Form(default=True),
    image_url: Optional[str] = Form(default=None),
    image: Optional[UploadFile] = File(default=None),
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    """Create a new food item, optionally uploading its image to Supabase Storage."""
    category = db.query(Category).filter(Category.id == category_id).first()
    if not category:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Category not found.")

    final_image_url = (image_url or "").strip()
    if image and image.filename:
        final_image_url = await upload_food_image(image)
    if not final_image_url:
        final_image_url = "/images/tt1.jpg"

    item = FoodItem(
        name=name.strip(),
        description=description.strip(),
        price=round(price, 2),
        category_id=category_id,
        is_available=is_available,
        image_url=final_image_url,
    )
    db.add(item)
    db.commit()
    db.refresh(item)

    return (
        db.query(FoodItem)
        .options(joinedload(FoodItem.category))
        .filter(FoodItem.id == item.id)
        .first()
    )


@router.put("/menu/{item_id}", response_model=FoodItemOut)
async def update_food_item(
    item_id: int,
    name: Optional[str] = Form(default=None),
    description: Optional[str] = Form(default=None),
    price: Optional[float] = Form(default=None),
    category_id: Optional[int] = Form(default=None),
    is_available: Optional[bool] = Form(default=None),
    image_url: Optional[str] = Form(default=None),
    image: Optional[UploadFile] = File(default=None),
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    """Update an existing food item (details, stock availability, or new image)."""
    item = db.query(FoodItem).filter(FoodItem.id == item_id).first()
    if not item:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Food item not found.")

    if name is not None:
        item.name = name.strip()
    if description is not None:
        item.description = description.strip()
    if price is not None:
        if price <= 0:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Price must be > 0.")
        item.price = round(price, 2)
    if category_id is not None:
        category = db.query(Category).filter(Category.id == category_id).first()
        if not category:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Category not found.")
        item.category_id = category_id
    if is_available is not None:
        item.is_available = is_available

    if image and image.filename:
        item.image_url = await upload_food_image(image)
    elif image_url is not None and image_url.strip():
        item.image_url = image_url.strip()

    db.commit()
    return (
        db.query(FoodItem)
        .options(joinedload(FoodItem.category))
        .filter(FoodItem.id == item.id)
        .first()
    )


@router.delete("/menu/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_food_item(
    item_id: int,
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    """Delete a food item from the menu."""
    item = db.query(FoodItem).filter(FoodItem.id == item_id).first()
    if not item:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Food item not found.")
    db.delete(item)
    db.commit()
    return None


@router.get("/orders", response_model=list[OrderOut])
def list_all_orders(
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    """List all customer orders (admin only)."""
    return (
        db.query(Order)
        .options(joinedload(Order.items))
        .order_by(Order.created_at.desc())
        .all()
    )


@router.patch("/orders/{order_id}/status", response_model=OrderOut)
def update_order_status(
    order_id: int,
    payload: OrderStatusUpdateRequest,
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    """Update an order's fulfillment status (Placed -> Preparing -> Out for delivery -> Delivered / Cancelled)."""
    order = (
        db.query(Order)
        .options(joinedload(Order.items))
        .filter(Order.id == order_id)
        .first()
    )
    if not order:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Order not found.")

    order.status = payload.status
    db.commit()
    db.refresh(order)
    return order
