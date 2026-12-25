import { createContext, useCallback, useContext, useEffect, useState } from "react";
import apiClient from "../api/client";
import { useAuth } from "./AuthContext";

const CartContext = createContext(null);

export function CartProvider({ children }) {
  const { user } = useAuth();
  const [cart, setCart] = useState({ items: [], total_items: 0, subtotal: 0 });
  const [cartLoading, setCartLoading] = useState(false);

  const fetchCart = useCallback(async () => {
    if (!user) {
      setCart({ items: [], total_items: 0, subtotal: 0 });
      return;
    }
    setCartLoading(true);
    try {
      const res = await apiClient.get("/api/cart");
      setCart(res.data);
    } catch {
      setCart({ items: [], total_items: 0, subtotal: 0 });
    } finally {
      setCartLoading(false);
    }
  }, [user]);

  useEffect(() => {
    fetchCart();
  }, [fetchCart]);

  const addToCart = async (foodItemId, quantity = 1) => {
    const res = await apiClient.post("/api/cart", {
      food_item_id: foodItemId,
      quantity,
    });
    setCart(res.data);
    return res.data;
  };

  const updateQuantity = async (cartItemId, quantity) => {
    const res = await apiClient.put(`/api/cart/${cartItemId}`, { quantity });
    setCart(res.data);
    return res.data;
  };

  const removeFromCart = async (cartItemId) => {
    const res = await apiClient.delete(`/api/cart/${cartItemId}`);
    setCart(res.data);
    return res.data;
  };

  const clearCartLocal = () => {
    setCart({ items: [], total_items: 0, subtotal: 0 });
  };

  return (
    <CartContext.Provider
      value={{
        cart,
        cartLoading,
        fetchCart,
        addToCart,
        updateQuantity,
        removeFromCart,
        clearCartLocal,
      }}
    >
      {children}
    </CartContext.Provider>
  );
}

export function useCart() {
  return useContext(CartContext);
}
