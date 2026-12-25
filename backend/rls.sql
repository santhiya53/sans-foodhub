-- Enable Row Level Security (RLS) on all 8 tables with NO public policies.
-- Because no permissive policies exist for anon/authenticated Supabase roles,
-- PostgREST / Supabase client keys cannot read or write these tables directly.
-- Only the FastAPI backend (connecting via SQLAlchemy session pooler) has access.

ALTER TABLE public.users ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.categories ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.food_items ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.cart_items ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.orders ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.order_items ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.coupons ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.contact_messages ENABLE ROW LEVEL SECURITY;
