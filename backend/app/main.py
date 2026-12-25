"""FastAPI application entry point for San's FoodHub."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.database import Base, engine
from app.routers import admin, auth, cart, contact, menu, offers, orders

# Create tables if they do not exist yet (safe for local dev & first run)
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="San's FoodHub API",
    description="Full-stack food ordering REST API built with FastAPI, SQLAlchemy, and Supabase.",
    version="1.0.0",
)

# Configure CORS for the React frontend
allowed_origins = [origin.strip() for origin in settings.FRONTEND_URL.split(",") if origin.strip()]
if "http://localhost:5173" not in allowed_origins:
    allowed_origins.append("http://localhost:5173")

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(menu.router)
app.include_router(cart.router)
app.include_router(offers.router)
app.include_router(orders.router)
app.include_router(contact.router)
app.include_router(admin.router)


@app.get("/api/health", tags=["Health"])
def health_check():
    """Simple health check endpoint."""
    return {"status": "ok", "service": "sans-foodhub-api"}
