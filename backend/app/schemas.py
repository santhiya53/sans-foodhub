"""Pydantic schemas for request validation and API responses."""

from datetime import datetime
from typing import Literal, Optional

from pydantic import BaseModel, EmailStr, Field

ORDER_STATUSES = ("Placed", "Preparing", "Out for delivery", "Delivered", "Cancelled")


# ---------- Auth & Users ----------

class UserRegister(BaseModel):
    name: str = Field(..., min_length=2, max_length=100)
    email: EmailStr
    password: str = Field(..., min_length=6, max_length=128)
    phone: Optional[str] = Field(default=None, max_length=20)
    address: Optional[str] = Field(default=None, max_length=500)


class UserLogin(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=1, max_length=128)


class UserUpdate(BaseModel):
    name: Optional[str] = Field(default=None, min_length=2, max_length=100)
    phone: Optional[str] = Field(default=None, max_length=20)
    address: Optional[str] = Field(default=None, max_length=500)


class UserOut(BaseModel):
    id: int
    name: str
    email: str
    phone: Optional[str] = None
    address: Optional[str] = None
    role: str
    created_at: datetime

    model_config = {"from_attributes": True}


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut


# ---------- Categories & Menu ----------

class CategoryOut(BaseModel):
    id: int
    name: str
    slug: str

    model_config = {"from_attributes": True}


class FoodItemOut(BaseModel):
    id: int
    name: str
    description: str
    price: float
    image_url: str
    category_id: Optional[int] = None
    category: Optional[CategoryOut] = None
    is_available: bool
    created_at: datetime

    model_config = {"from_attributes": True}


# ---------- Cart ----------

class CartAddRequest(BaseModel):
    food_item_id: int = Field(..., gt=0)
    quantity: int = Field(default=1, ge=1, le=20)


class CartUpdateRequest(BaseModel):
    quantity: int = Field(..., ge=1, le=20)


class CartItemOut(BaseModel):
    id: int
    food_item_id: int
    quantity: int
    food_item: FoodItemOut
    line_total: float


class CartSummaryOut(BaseModel):
    items: list[CartItemOut]
    total_items: int
    subtotal: float


# ---------- Coupons & Offers ----------

class CouponOut(BaseModel):
    id: int
    code: str
    description: str
    discount_percent: int
    min_order_amount: float
    is_active: bool
    expires_at: Optional[datetime] = None

    model_config = {"from_attributes": True}


class CouponValidateRequest(BaseModel):
    code: str = Field(..., min_length=2, max_length=40)


class CouponValidateResponse(BaseModel):
    valid: bool
    code: str
    discount_percent: int
    discount_amount: float
    final_total: float
    message: str


# ---------- Orders ----------

class OrderCreateRequest(BaseModel):
    delivery_address: str = Field(..., min_length=5, max_length=500)
    phone: str = Field(..., min_length=7, max_length=20)
    payment_method: Literal["cod", "dummy_online"]
    coupon_code: Optional[str] = Field(default=None, max_length=40)


class OrderItemOut(BaseModel):
    id: int
    food_item_id: Optional[int] = None
    item_name: str
    unit_price: float
    quantity: int

    model_config = {"from_attributes": True}


class OrderOut(BaseModel):
    id: int
    user_id: int
    subtotal: float
    discount_amount: float
    total_amount: float
    coupon_code: Optional[str] = None
    payment_method: str
    payment_status: str
    status: str
    delivery_address: str
    phone: str
    created_at: datetime
    items: list[OrderItemOut]

    model_config = {"from_attributes": True}


class OrderStatusUpdateRequest(BaseModel):
    status: Literal["Placed", "Preparing", "Out for delivery", "Delivered", "Cancelled"]


# ---------- Contact ----------

class ContactCreateRequest(BaseModel):
    name: str = Field(..., min_length=2, max_length=100)
    email: EmailStr
    subject: str = Field(..., min_length=3, max_length=150)
    message: str = Field(..., min_length=5, max_length=2000)


class ContactOut(BaseModel):
    id: int
    name: str
    email: str
    subject: str
    message: str
    created_at: datetime

    model_config = {"from_attributes": True}


# ---------- Admin Dashboard ----------

class TopSellingItemOut(BaseModel):
    item_name: str
    total_quantity: int
    total_revenue: float


class AdminDashboardOut(BaseModel):
    total_orders: int
    total_revenue: float
    pending_orders: int
    total_menu_items: int
    top_selling_items: list[TopSellingItemOut]
