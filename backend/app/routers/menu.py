"""Public menu and category browsing routes."""

from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session, joinedload

from app.database import get_db
from app.models import Category, FoodItem
from app.schemas import CategoryOut, FoodItemOut

router = APIRouter(prefix="/api", tags=["Menu"])


@router.get("/categories", response_model=list[CategoryOut])
def list_categories(db: Session = Depends(get_db)):
    """Return all food categories."""
    return db.query(Category).order_by(Category.id.asc()).all()


@router.get("/menu", response_model=list[FoodItemOut])
def list_menu(
    search: Optional[str] = Query(default=None, max_length=100),
    category: Optional[str] = Query(default=None, max_length=60),
    sort: Optional[str] = Query(default=None, pattern="^(price_asc|price_desc|newest)$"),
    db: Session = Depends(get_db),
):
    """List food items with optional search, category slug/name filter, and price sort."""
    query = db.query(FoodItem).options(joinedload(FoodItem.category))

    if search and search.strip():
        term = f"%{search.strip()}%"
        query = query.filter(
            (FoodItem.name.ilike(term)) | (FoodItem.description.ilike(term))
        )

    if category and category.strip():
        cat_term = category.strip().lower()
        query = query.join(Category).filter(
            (Category.slug == cat_term) | (Category.name.ilike(category.strip()))
        )

    if sort == "price_asc":
        query = query.order_by(FoodItem.price.asc())
    elif sort == "price_desc":
        query = query.order_by(FoodItem.price.desc())
    else:
        query = query.order_by(FoodItem.id.asc())

    return query.all()


@router.get("/menu/{item_id}", response_model=FoodItemOut)
def get_menu_item(item_id: int, db: Session = Depends(get_db)):
    """Get a single food item by ID."""
    item = (
        db.query(FoodItem)
        .options(joinedload(FoodItem.category))
        .filter(FoodItem.id == item_id)
        .first()
    )
    if not item:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Food item not found.")
    return item
