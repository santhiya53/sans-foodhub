"""Seed script: creates tables, enables RLS on Postgres, and inserts/updates 49 dishes."""

from datetime import datetime, timedelta, timezone
from pathlib import Path

import httpx
from sqlalchemy import text

from app.config import settings
from app.database import Base, SessionLocal, engine
from app.models import Category, Coupon, FoodItem, User
from app.security import hash_password

CATEGORIES = [
    {"name": "Veg", "slug": "veg"},
    {"name": "Non-veg", "slug": "non-veg"},
    {"name": "Desserts", "slug": "desserts"},
    {"name": "Drinks", "slug": "drinks"},
    {"name": "Snacks", "slug": "snacks"},
]

# Original 18 items from index.html + 1 dessert + 30 South Indian & popular dishes (all with unique matching images)
SEED_FOOD_ITEMS = [
    # --- Original 18 items from index.html ---
    {"name": "Spicy Burger", "description": "Crispy spiced patty layered with fresh lettuce, jalapenos, and house sauce.", "price": 99.00, "image_url": "/assets/food/spicy-burger.jpg", "category_slug": "snacks"},
    {"name": "Cheesy Chicken", "description": "Tender grilled chicken smothered in rich melted cheddar and mozzarella.", "price": 149.00, "image_url": "/assets/food/cheesy-chicken.jpg", "category_slug": "non-veg"},
    {"name": "Fried Chicken", "description": "Golden crispy fried chicken seasoned with our signature spice blend.", "price": 169.00, "image_url": "/assets/food/fried-chicken.jpg", "category_slug": "non-veg"},
    {"name": "Burger & Fries", "description": "Juicy classic burger served alongside crispy salted French fries.", "price": 199.00, "image_url": "/assets/food/burger-and-fries.jpg", "category_slug": "snacks"},
    {"name": "Crunchy Chicken", "description": "Extra-crunchy chicken strips served hot with tangy garlic dip.", "price": 180.00, "image_url": "/assets/food/crunchy-chicken.jpg", "category_slug": "non-veg"},
    {"name": "Biryani", "description": "Fragrant basmati rice slow-cooked with aromatic spices and rich masala.", "price": 200.00, "image_url": "/assets/food/biryani.jpg", "category_slug": "non-veg"},
    {"name": "Sandwich", "description": "Toasted café-style sandwich packed with fresh veggies, herbs, and cheese.", "price": 99.00, "image_url": "/assets/food/sandwich.jpg", "category_slug": "veg"},
    {"name": "White Sauce Pasta", "description": "Creamy Alfredo penne pasta tossed with sweet corn, broccoli, and herbs.", "price": 169.00, "image_url": "/assets/food/white-sauce-pasta.jpg", "category_slug": "veg"},
    {"name": "Noodles", "description": "Wok-tossed street-style hakka noodles with crunchy vegetables.", "price": 110.00, "image_url": "/assets/food/noodles.jpg", "category_slug": "veg"},
    {"name": "Pizza", "description": "Oven-baked crust topped with tangy tomato sauce, mozzarella, and herbs.", "price": 150.00, "image_url": "/assets/food/pizza.jpg", "category_slug": "veg"},
    {"name": "Chicken Nuggets", "description": "Bite-sized golden chicken nuggets, crispy outside and juicy inside.", "price": 99.00, "image_url": "/assets/food/chicken-nuggets.jpg", "category_slug": "snacks"},
    {"name": "Spicy Legs", "description": "Fiery marinated chicken drumsticks roasted to smoky perfection.", "price": 100.00, "image_url": "/assets/food/spicy-legs.jpg", "category_slug": "non-veg"},
    {"name": "Momos", "description": "Steamed dumplings stuffed with seasoned veggies, served with spicy chutney.", "price": 90.00, "image_url": "/assets/food/momos.jpg", "category_slug": "snacks"},
    {"name": "Fried Rice", "description": "Aromatic Indo-Chinese fried rice tossed with fresh vegetables and soy.", "price": 150.00, "image_url": "/assets/food/fried-rice.jpg", "category_slug": "veg"},
    {"name": "Paneer Butter Masala", "description": "Soft paneer cubes simmered in a velvety spiced tomato-butter gravy.", "price": 149.00, "image_url": "/assets/food/paneer-butter-masala.jpg", "category_slug": "veg"},
    {"name": "Alpha & Kuboos", "description": "Charcoal-grilled Alfaham chicken served with soft kuboos and garlic mayo.", "price": 299.00, "image_url": "/assets/food/alpha-kuboos.jpg", "category_slug": "non-veg"},
    {"name": "2 Mojitos", "description": "Refreshing pair of chilled mint-lime mojitos to cool down your meal.", "price": 110.00, "image_url": "/assets/food/mojitos.jpg", "category_slug": "drinks"},
    {"name": "Cheese Loaded Chicken Pizza", "description": "Double-cheese crust loaded with spiced roast chicken and peppers.", "price": 199.00, "image_url": "/assets/food/chicken-pizza.jpg", "category_slug": "non-veg"},
    {"name": "Chocolate Lava Cake", "description": "Warm chocolate cake with a rich molten fudge center.", "price": 120.00, "image_url": "/assets/food/chocolate-lava-cake.jpg", "category_slug": "desserts"},

    # --- 6 New Veg Items (South Indian & Popular) ---
    {"name": "Masala Dosa", "description": "Crispy golden rice-lentil crepe stuffed with spiced potato masala, served with sambar and chutneys.", "price": 80.00, "image_url": "/assets/food/masala-dosa.jpg", "category_slug": "veg"},
    {"name": "Idli Sambar", "description": "Soft steamed rice cakes served with hot piping sambar and fresh coconut chutney.", "price": 60.00, "image_url": "/assets/food/idli-sambar.jpg", "category_slug": "veg"},
    {"name": "Ghee Roast", "description": "Paper-thin crispy South Indian dosa roasted in pure aromatic desi ghee.", "price": 110.00, "image_url": "/assets/food/ghee-roast.jpg", "category_slug": "veg"},
    {"name": "Paneer Tikka", "description": "Smoky tandoor-grilled paneer cubes marinated in yogurt and spices.", "price": 180.00, "image_url": "/assets/food/paneer-tikka.jpg", "category_slug": "veg"},
    {"name": "Veg Kothu Parotta", "description": "Flaky shredded parotta stir-fried with spicy veg salna, onions, and curry leaves.", "price": 130.00, "image_url": "/assets/food/veg-kothu-parotta.jpg", "category_slug": "veg"},
    {"name": "Curd Rice", "description": "Cool creamy yogurt rice tempered with mustard seeds, curry leaves, and pomegranate.", "price": 75.00, "image_url": "/assets/food/curd-rice.jpg", "category_slug": "veg"},

    # --- 6 New Non-veg Items (South Indian & Popular) ---
    {"name": "Chicken Chettinad", "description": "Fiery South Indian chicken curry simmered with roasted Chettinad spices and curry leaves.", "price": 220.00, "image_url": "/assets/food/chicken-chettinad.jpg", "category_slug": "non-veg"},
    {"name": "Mutton Biryani", "description": "Slow-cooked dum biryani with tender mutton pieces and fragrant seeraga samba rice.", "price": 280.00, "image_url": "/assets/food/mutton-biryani.jpg", "category_slug": "non-veg"},
    {"name": "Fish Fry", "description": "Crispy pan-seared fish marinated in red chilli, turmeric, and fresh lemon.", "price": 190.00, "image_url": "/assets/food/fish-fry.jpg", "category_slug": "non-veg"},
    {"name": "Chicken 65", "description": "Deep-fried spicy bite-sized boneless chicken tossed with curry leaves and green chillies.", "price": 170.00, "image_url": "/assets/food/chicken-65.jpg", "category_slug": "non-veg"},
    {"name": "Egg Kothu Parotta", "description": "Shredded flaky parotta wok-tossed with scrambled eggs, onions, and pepper masala.", "price": 150.00, "image_url": "/assets/food/egg-kothu-parotta.jpg", "category_slug": "non-veg"},
    {"name": "Prawn Masala", "description": "Juicy prawns cooked in a rich onion-tomato masala with freshly ground black pepper.", "price": 250.00, "image_url": "/assets/food/prawn-masala.jpg", "category_slug": "non-veg"},

    # --- 6 New Desserts (South Indian & Popular) ---
    {"name": "Gulab Jamun", "description": "Soft milk-solid dumplings soaked in warm rose-cardamom sugar syrup.", "price": 70.00, "image_url": "/assets/food/gulab-jamun.jpg", "category_slug": "desserts"},
    {"name": "Payasam", "description": "Traditional South Indian vermicelli and milk pudding garnished with roasted cashews.", "price": 80.00, "image_url": "/assets/food/payasam.jpg", "category_slug": "desserts"},
    {"name": "Mysore Pak", "description": "Melt-in-the-mouth gram flour and pure ghee traditional sweet fudge.", "price": 90.00, "image_url": "/assets/food/mysore-pak.jpg", "category_slug": "desserts"},
    {"name": "Jigarthanda", "description": "Madurai's iconic chilled dessert drink with almond gum, basundi, and ice cream.", "price": 110.00, "image_url": "/assets/food/jigarthanda.jpg", "category_slug": "desserts"},
    {"name": "Kesari", "description": "Warm saffron-infused semolina sweet topped with ghee-roasted cashews and raisins.", "price": 65.00, "image_url": "/assets/food/kesari.jpg", "category_slug": "desserts"},
    {"name": "Brownie Sundae", "description": "Warm fudgy chocolate brownie topped with vanilla ice cream and chocolate sauce.", "price": 140.00, "image_url": "/assets/food/brownie-sundae.jpg", "category_slug": "desserts"},

    # --- 6 New Drinks (South Indian & Popular) ---
    {"name": "Filter Coffee", "description": "Authentic South Indian degree filter coffee frothed to perfection in a brass davara.", "price": 45.00, "image_url": "/assets/food/filter-coffee.jpg", "category_slug": "drinks"},
    {"name": "Masala Chai", "description": "Aromatic spiced Indian tea brewed with fresh ginger, cardamom, and milk.", "price": 35.00, "image_url": "/assets/food/masala-chai.jpg", "category_slug": "drinks"},
    {"name": "Rose Milk", "description": "Chilled sweet milk infused with fragrant rose syrup and basil seeds.", "price": 60.00, "image_url": "/assets/food/rose-milk.jpg", "category_slug": "drinks"},
    {"name": "Mango Lassi", "description": "Thick creamy yogurt smoothie blended with ripe Alphonso mangoes.", "price": 85.00, "image_url": "/assets/food/mango-lassi.jpg", "category_slug": "drinks"},
    {"name": "Nannari Sarbath", "description": "Cooling traditional herbal root syrup mixed with fresh lemon juice.", "price": 50.00, "image_url": "/assets/food/nannari-sarbath.jpg", "category_slug": "drinks"},
    {"name": "Fresh Lime Soda", "description": "Sparkling chilled lime refresher, available sweet and salted.", "price": 55.00, "image_url": "/assets/food/fresh-lime-soda.jpg", "category_slug": "drinks"},

    # --- 6 New Snacks (South Indian & Popular) ---
    {"name": "Medu Vada", "description": "Crispy golden lentil doughnuts, fluffy inside, served with coconut chutney and sambar.", "price": 55.00, "image_url": "/assets/food/medu-vada.jpg", "category_slug": "snacks"},
    {"name": "Samosa (2 pcs)", "description": "Crispy pastry triangles stuffed with spiced potatoes and green peas.", "price": 45.00, "image_url": "/assets/food/samosa.jpg", "category_slug": "snacks"},
    {"name": "Onion Pakoda", "description": "Crunchy gram-flour onion fritters spiced with fennel and curry leaves.", "price": 60.00, "image_url": "/assets/food/onion-pakoda.jpg", "category_slug": "snacks"},
    {"name": "Paneer Puff", "description": "Flaky golden bakery puff filled with spiced paneer masala.", "price": 50.00, "image_url": "/assets/food/paneer-puff.jpg", "category_slug": "snacks"},
    {"name": "Gobi Manchurian", "description": "Crispy cauliflower florets tossed in a tangy Indo-Chinese garlic-soy glaze.", "price": 130.00, "image_url": "/assets/food/gobi-manchurian.jpg", "category_slug": "snacks"},
    {"name": "Masala Corn", "description": "Steamed sweet corn tossed with butter, chaat masala, and fresh lime.", "price": 70.00, "image_url": "/assets/food/masala-corn.jpg", "category_slug": "snacks"},
]

SEED_COUPONS = [
    {
        "code": "WELCOME20",
        "description": "Flat 20% off on your order above ₹199!",
        "discount_percent": 20,
        "min_order_amount": 199.00,
    },
    {
        "code": "FOODHUB10",
        "description": "10% off on all orders above ₹99.",
        "discount_percent": 10,
        "min_order_amount": 99.00,
    },
    {
        "code": "FEAST25",
        "description": "25% off on party orders above ₹499.",
        "discount_percent": 25,
        "min_order_amount": 499.00,
    },
]


def upload_local_image_to_supabase(local_rel_path: str) -> str:
    """Upload a local frontend/public image file to Supabase Storage if configured."""
    if not settings.SUPABASE_URL or not settings.SUPABASE_SERVICE_KEY:
        return local_rel_path

    rel = local_rel_path.lstrip("/")
    public_dir = Path(__file__).resolve().parents[2] / "frontend" / "public"
    file_path = public_dir / rel
    if not file_path.exists():
        return local_rel_path

    base_url = settings.SUPABASE_URL.rstrip("/")
    bucket = settings.SUPABASE_STORAGE_BUCKET
    object_name = f"seed/{file_path.name}"
    upload_url = f"{base_url}/storage/v1/object/{bucket}/{object_name}"

    ext = file_path.suffix.lower()
    mime = {
        ".jpg": "image/jpeg",
        ".jpeg": "image/jpeg",
        ".png": "image/png",
        ".webp": "image/webp",
        ".avif": "image/avif",
    }.get(ext, "application/octet-stream")

    headers = {
        "Authorization": f"Bearer {settings.SUPABASE_SERVICE_KEY}",
        "apikey": settings.SUPABASE_SERVICE_KEY,
        "Content-Type": mime,
        "x-upsert": "true",
    }

    try:
        resp = httpx.post(upload_url, headers=headers, content=file_path.read_bytes(), timeout=15.0)
        if resp.status_code in (200, 201):
            return f"{base_url}/storage/v1/object/public/{bucket}/{object_name}"
    except Exception:
        pass

    return local_rel_path


def enable_postgres_rls(db):
    """Enable Row Level Security on all 8 tables when running on PostgreSQL/Supabase."""
    if engine.dialect.name != "postgresql":
        return

    tables = [
        "users",
        "categories",
        "food_items",
        "cart_items",
        "orders",
        "order_items",
        "coupons",
        "contact_messages",
    ]
    for table in tables:
        db.execute(text(f"ALTER TABLE public.{table} ENABLE ROW LEVEL SECURITY;"))
    db.commit()
    print("Row Level Security (RLS) enabled on all 8 PostgreSQL tables.")


def seed_database():
    """Populate initial categories, 49 food items, coupons, and admin user without duplicates."""
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        enable_postgres_rls(db)

        # 1. Categories
        slug_to_category = {}
        for cat_data in CATEGORIES:
            cat = db.query(Category).filter(Category.slug == cat_data["slug"]).first()
            if not cat:
                cat = Category(**cat_data)
                db.add(cat)
                db.flush()
            slug_to_category[cat.slug] = cat

        # 2. Food items (skip duplicates, update image_url if it still points to old /images/)
        uploaded_cache: dict[str, str] = {}
        added_count = 0
        updated_count = 0
        for item_data in SEED_FOOD_ITEMS:
            local_path = item_data["image_url"]
            if local_path not in uploaded_cache:
                uploaded_cache[local_path] = upload_local_image_to_supabase(local_path)
            target_url = uploaded_cache[local_path]

            existing = db.query(FoodItem).filter(FoodItem.name == item_data["name"]).first()
            if existing:
                if existing.image_url != target_url:
                    existing.image_url = target_url
                    updated_count += 1
                continue

            db.add(
                FoodItem(
                    name=item_data["name"],
                    description=item_data["description"],
                    price=item_data["price"],
                    image_url=target_url,
                    category_id=slug_to_category[item_data["category_slug"]].id,
                    is_available=True,
                )
            )
            added_count += 1

        # 3. Coupons
        for coupon_data in SEED_COUPONS:
            existing = db.query(Coupon).filter(Coupon.code == coupon_data["code"]).first()
            if not existing:
                db.add(
                    Coupon(
                        code=coupon_data["code"],
                        description=coupon_data["description"],
                        discount_percent=coupon_data["discount_percent"],
                        min_order_amount=coupon_data["min_order_amount"],
                        is_active=True,
                        expires_at=datetime.now(timezone.utc) + timedelta(days=365),
                    )
                )

        # 4. Admin user from .env
        admin_email = settings.ADMIN_EMAIL.lower()
        admin = db.query(User).filter(User.email == admin_email).first()
        if not admin:
            db.add(
                User(
                    name=settings.ADMIN_NAME,
                    email=admin_email,
                    password_hash=hash_password(settings.ADMIN_PASSWORD),
                    role="admin",
                )
            )
        else:
            admin.role = "admin"

        db.commit()
        print(f"Database seeded successfully! Added {added_count} new items, updated {updated_count} image paths.")
    finally:
        db.close()


if __name__ == "__main__":
    seed_database()
