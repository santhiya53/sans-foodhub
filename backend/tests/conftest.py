"""Pytest fixtures using an isolated SQLite test database."""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base, get_db
from app.main import app
from app.models import Category, Coupon, FoodItem, User
from app.security import hash_password

TEST_DATABASE_URL = "sqlite:///:memory:"

engine = create_engine(
    TEST_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@pytest.fixture(autouse=True)
def reset_db():
    """Recreate all tables and seed baseline test data before each test."""
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)

    db = TestingSessionLocal()
    try:
        veg = Category(name="Veg", slug="veg")
        non_veg = Category(name="Non-veg", slug="non-veg")
        db.add_all([veg, non_veg])
        db.flush()

        db.add_all(
            [
                FoodItem(
                    name="Spicy Burger",
                    description="Tasty burger",
                    price=99.00,
                    image_url="/images/tt1.jpg",
                    category_id=veg.id,
                    is_available=True,
                ),
                FoodItem(
                    name="Biryani",
                    description="Aromatic biryani",
                    price=200.00,
                    image_url="/images/sa3.jpg",
                    category_id=non_veg.id,
                    is_available=True,
                ),
                FoodItem(
                    name="Sold Out Item",
                    description="Unavailable",
                    price=150.00,
                    image_url="/images/tt2.jpg",
                    category_id=non_veg.id,
                    is_available=False,
                ),
            ]
        )

        db.add(
            Coupon(
                code="SAVE10",
                description="10% off",
                discount_percent=10,
                min_order_amount=100.00,
                is_active=True,
            )
        )

        db.add(
            User(
                name="Admin User",
                email="admin@test.com",
                password_hash=hash_password("AdminPass123"),
                role="admin",
            )
        )
        db.commit()
    finally:
        db.close()


@pytest.fixture()
def client():
    """FastAPI TestClient wired to the isolated test DB."""

    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


def register_and_get_headers(client: TestClient, email: str = "user@test.com", name: str = "Test User"):
    """Helper to register a customer and return Authorization headers."""
    resp = client.post(
        "/api/auth/register",
        json={"name": name, "email": email, "password": "Password123"},
    )
    assert resp.status_code == 201
    token = resp.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}
