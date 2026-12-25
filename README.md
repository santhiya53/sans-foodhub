# San's FoodHub — Full-Stack Food Ordering Web App

A complete Python Full-Stack food ordering application built with **React (Vite + Bootstrap 5)** and **FastAPI + SQLAlchemy + Supabase (PostgreSQL & Storage)**.

---

## Features

### Customer Features
- **Home Page**: Responsive hero carousel (`object-fit: cover`), 18+ featured dishes with `₹` pricing, About section, and accessible dark footer.
- **Menu Page**: Live search, category filtering (`Veg`, `Non-veg`, `Desserts`, `Drinks`, `Snacks`), and price sorting (`Low to High`, `High to Low`).
- **Authentication & Profile**: Register, login, logout, and update delivery details (JWT + Argon2 password hashing).
- **Persistent Cart**: Add, update quantity, and remove items; saved in PostgreSQL so it persists across page refreshes.
- **Offers & Coupons**: View active coupon codes and apply them at checkout (discounts calculated on the server).
- **Checkout & Orders**: Delivery address, phone validation, Cash on Delivery (COD), and a clearly labelled **Dummy Online Payment** option. Track order status (`Placed` → `Preparing` → `Out for delivery` → `Delivered` or `Cancelled`) and cancel `Placed` orders.
- **Contact Form**: Customer inquiries saved directly to the database.

### Admin Features
- **Protected Admin Login**: Role-based access control (`admin` account seeded from `.env`).
- **Dashboard**: Total orders, total revenue (excluding cancelled orders), active/pending orders, and top-selling items.
- **Menu Management**: Add, edit, delete food items, upload images via FastAPI to **Supabase Storage**, and toggle out-of-stock status.
- **Order Management**: View all customer orders and update fulfillment status in real time.

---

## Tech Stack
- **Frontend**: React 18, Vite, React Router, Bootstrap 5, Axios
- **Backend**: Python, FastAPI, SQLAlchemy, Pydantic, `argon2-cffi`, `PyJWT`
- **Database & Storage**: Supabase (PostgreSQL via Session Pooler + Supabase Storage)
- **Testing**: `pytest`

---

## Database Diagram

```mermaid
erDiagram
    USERS ||--o{ CART_ITEMS : has
    USERS ||--o{ ORDERS : places
    CATEGORIES ||--o{ FOOD_ITEMS : contains
    FOOD_ITEMS ||--o{ CART_ITEMS : in
    FOOD_ITEMS ||--o{ ORDER_ITEMS : ordered_as
    ORDERS ||--|{ ORDER_ITEMS : includes

    USERS {
        int id PK
        string name
        string email
        string password_hash
        string phone
        string address
        string role
        datetime created_at
    }
    CATEGORIES {
        int id PK
        string name
        string slug
    }
    FOOD_ITEMS {
        int id PK
        string name
        text description
        numeric price
        text image_url
        int category_id FK
        boolean is_available
    }
    CART_ITEMS {
        int id PK
        int user_id FK
        int food_item_id FK
        int quantity
    }
    ORDERS {
        int id PK
        int user_id FK
        numeric subtotal
        numeric discount_amount
        numeric total_amount
        string coupon_code
        string payment_method
        string payment_status
        string status
        text delivery_address
        string phone
        datetime created_at
    }
    ORDER_ITEMS {
        int id PK
        int order_id FK
        int food_item_id FK
        string item_name
        numeric unit_price
        int quantity
    }
    COUPONS {
        int id PK
        string code
        string description
        int discount_percent
        numeric min_order_amount
        boolean is_active
        datetime expires_at
    }
    CONTACT_MESSAGES {
        int id PK
        string name
        string email
        string subject
        text message
        datetime created_at
    }
```

> **Security Note:** Row Level Security (RLS) is enabled on all 8 tables in Supabase (`backend/rls.sql`) with **no public policies**, so only the FastAPI backend can read or write data.

---

## Environment Variables

### Backend (`backend/.env`)
| Variable | Description |
| :--- | :--- |
| `DATABASE_URL` | Supabase PostgreSQL Session Pooler URI (`postgresql+psycopg://...`) |
| `JWT_SECRET_KEY` | Strong random secret key for signing JWTs |
| `JWT_ALGORITHM` | `HS256` |
| `JWT_EXPIRE_MINUTES` | Token expiry in minutes (default `1440`) |
| `ADMIN_NAME` | Default admin display name |
| `ADMIN_EMAIL` | Default admin login email |
| `ADMIN_PASSWORD` | Default admin password (hashed with Argon2 by `seed.py`) |
| `SUPABASE_URL` | Your Supabase project URL |
| `SUPABASE_SERVICE_KEY` | Supabase `service_role` / secret key (server-side only!) |
| `SUPABASE_STORAGE_BUCKET` | Public bucket name (`food-images`) |
| `FRONTEND_URL` | Frontend origin for CORS (`http://localhost:5173`) |

### Frontend (`frontend/.env`)
| Variable | Description |
| :--- | :--- |
| `VITE_API_URL` | FastAPI backend URL (`http://localhost:8000`) |

---

## Local Setup Steps

### 1. Supabase Setup
1. Create a project on [Supabase](https://supabase.com).
2. Open **Connect → Session pooler**, copy the PostgreSQL URI, replace `postgresql://` with `postgresql+psycopg://` and fill in your DB password.
3. In **Storage**, create a public bucket named `food-images`.
4. Copy **Project URL** and **service_role key** from **Project Settings → API** into `backend/.env`.

### 2. Backend Setup
```powershell
cd sans-foodhub/backend
copy .env.example .env
# Edit .env with your Supabase credentials
python -m venv .venv
.\.venv\Scripts\pip.exe install -r requirements.txt
.\.venv\Scripts\python.exe -m app.seed
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --port 8000
```

Run backend tests:
```powershell
.\.venv\Scripts\python.exe -m pytest -v
```

### 3. Frontend Setup
```powershell
cd sans-foodhub/frontend
copy .env.example .env
npm install
npm run dev
```
Open `http://localhost:5173` in your browser.

---

## API Endpoints

| Method | Endpoint | Access | Description |
| :--- | :--- | :--- | :--- |
| `GET` | `/api/health` | Public | Health check |
| `POST` | `/api/auth/register` | Public | Register customer account |
| `POST` | `/api/auth/login` | Public | Login & get JWT |
| `GET` | `/api/auth/me` | Auth | Get current user profile |
| `PUT` | `/api/auth/me` | Auth | Update profile |
| `GET` | `/api/categories` | Public | List food categories |
| `GET` | `/api/menu` | Public | List/search/filter/sort menu items |
| `GET` | `/api/menu/{id}` | Public | Get single food item |
| `GET` | `/api/cart` | Auth | Get user cart & server subtotal |
| `POST` | `/api/cart` | Auth | Add item to cart |
| `PUT` | `/api/cart/{id}` | Auth | Update cart item quantity |
| `DELETE` | `/api/cart/{id}` | Auth | Remove item from cart |
| `GET` | `/api/offers` | Public | List active coupons |
| `POST` | `/api/offers/validate` | Auth | Validate coupon against cart |
| `POST` | `/api/orders` | Auth | Place order (server-side totals) |
| `GET` | `/api/orders` | Auth | List logged-in user's orders |
| `GET` | `/api/orders/{id}` | Auth | Get single user order |
| `PATCH` | `/api/orders/{id}/cancel` | Auth | Cancel order if `Placed` |
| `POST` | `/api/contact` | Public | Submit contact message |
| `GET` | `/api/admin/dashboard` | Admin | Revenue, order counts, top items |
| `POST` | `/api/admin/menu` | Admin | Create food item + image upload |
| `PUT` | `/api/admin/menu/{id}` | Admin | Update item / toggle stock |
| `DELETE` | `/api/admin/menu/{id}` | Admin | Delete food item |
| `GET` | `/api/admin/orders` | Admin | List all orders |
| `PATCH` | `/api/admin/orders/{id}/status` | Admin | Update order status |

---

## Screenshots
- *Home Page*: `docs/screenshots/home.png` *(add after capturing)*
- *Menu & Filters*: `docs/screenshots/menu.png`
- *Cart & Checkout*: `docs/screenshots/checkout.png`
- *Admin Dashboard*: `docs/screenshots/admin-dashboard.png`
