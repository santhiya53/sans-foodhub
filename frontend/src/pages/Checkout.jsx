import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import apiClient from "../api/client";
import { useAuth } from "../context/AuthContext";
import { useCart } from "../context/CartContext";

export default function Checkout() {
  const { user } = useAuth();
  const { cart, clearCartLocal } = useCart();
  const navigate = useNavigate();

  const [address, setAddress] = useState(user?.address || "");
  const [phone, setPhone] = useState(user?.phone || "");
  const [paymentMethod, setPaymentMethod] = useState("cod");
  const [couponCode, setCouponCode] = useState("");
  const [couponPreview, setCouponPreview] = useState(null);
  const [couponError, setCouponError] = useState("");
  const [placing, setPlacing] = useState(false);
  const [error, setError] = useState("");

  if (cart.items.length === 0) {
    return (
      <div className="container py-5 text-center">
        <div className="alert alert-info">
          Your cart is empty. <Link to="/menu">Browse the menu</Link> before checking out.
        </div>
      </div>
    );
  }

  const handleApplyCoupon = async () => {
    if (!couponCode.trim()) return;
    setCouponError("");
    setCouponPreview(null);
    try {
      const res = await apiClient.post("/api/offers/validate", { code: couponCode.trim() });
      setCouponPreview(res.data);
    } catch (err) {
      setCouponError(err.response?.data?.detail || "Invalid coupon code.");
    }
  };

  const handlePlaceOrder = async (e) => {
    e.preventDefault();
    setPlacing(true);
    setError("");
    try {
      await apiClient.post("/api/orders", {
        delivery_address: address,
        phone,
        payment_method: paymentMethod,
        coupon_code: couponPreview ? couponPreview.code : couponCode.trim() || null,
      });
      clearCartLocal();
      navigate("/orders", { state: { orderSuccess: true } });
    } catch (err) {
      setError(err.response?.data?.detail || "Could not place order. Please check your details.");
    } finally {
      setPlacing(false);
    }
  };

  const subtotal = Number(cart.subtotal);
  const discount = couponPreview ? Number(couponPreview.discount_amount) : 0;
  const finalTotal = Math.max(subtotal - discount, 0);

  return (
    <div className="container py-5">
      <h1 className="fw-bold mb-4">Checkout</h1>
      {error && <div className="alert alert-danger">{error}</div>}

      <div className="row g-4">
        <div className="col-lg-7">
          <form onSubmit={handlePlaceOrder} className="card shadow-sm border-0">
            <div className="card-body p-4">
              <h5 className="fw-bold mb-3">Delivery Details</h5>

              <div className="mb-3">
                <label className="form-label">Delivery Address</label>
                <textarea
                  className="form-control"
                  rows="3"
                  required
                  minLength={5}
                  placeholder="House/Flat No, Street, Area, City"
                  value={address}
                  onChange={(e) => setAddress(e.target.value)}
                />
              </div>

              <div className="mb-4">
                <label className="form-label">Phone Number</label>
                <input
                  type="tel"
                  className="form-control"
                  required
                  minLength={7}
                  placeholder="10-digit mobile number"
                  value={phone}
                  onChange={(e) => setPhone(e.target.value)}
                />
              </div>

              <h5 className="fw-bold mb-3">Payment Method</h5>
              <div className="form-check mb-2">
                <input
                  className="form-check-input"
                  type="radio"
                  name="paymentMethod"
                  id="payCod"
                  checked={paymentMethod === "cod"}
                  onChange={() => setPaymentMethod("cod")}
                />
                <label className="form-check-label fw-semibold" htmlFor="payCod">
                  Cash on Delivery (COD)
                </label>
              </div>
              <div className="form-check mb-4">
                <input
                  className="form-check-input"
                  type="radio"
                  name="paymentMethod"
                  id="payDummy"
                  checked={paymentMethod === "dummy_online"}
                  onChange={() => setPaymentMethod("dummy_online")}
                />
                <label className="form-check-label fw-semibold" htmlFor="payDummy">
                  Dummy Online Payment (Demo Only &mdash; No Real Money Charged)
                </label>
                <div className="form-text">
                  Simulates an instant online payment for portfolio demonstration.
                </div>
              </div>

              <button type="submit" className="btn btn-success btn-lg w-100" disabled={placing}>
                {placing ? "Placing Order..." : `Place Order (₹${finalTotal.toFixed(2)})`}
              </button>
            </div>
          </form>
        </div>

        <div className="col-lg-5">
          <div className="card shadow-sm border-0 mb-3">
            <div className="card-body">
              <h5 className="fw-bold mb-3">Have a Coupon?</h5>
              <div className="input-group mb-2">
                <input
                  type="text"
                  className="form-control"
                  placeholder="Enter code (e.g. WELCOME20)"
                  value={couponCode}
                  onChange={(e) => setCouponCode(e.target.value.toUpperCase())}
                />
                <button
                  type="button"
                  className="btn btn-outline-primary"
                  onClick={handleApplyCoupon}
                >
                  Apply
                </button>
              </div>
              {couponError && <div className="text-danger small">{couponError}</div>}
              {couponPreview && (
                <div className="text-success small fw-semibold">{couponPreview.message}</div>
              )}
            </div>
          </div>

          <div className="card shadow-sm border-0">
            <div className="card-body">
              <h5 className="fw-bold mb-3">Order Summary</h5>
              <ul className="list-unstyled mb-3">
                {cart.items.map((item) => (
                  <li key={item.id} className="d-flex justify-content-between small mb-1">
                    <span>
                      {item.food_item.name} &times; {item.quantity}
                    </span>
                    <span>₹{Number(item.line_total).toFixed(2)}</span>
                  </li>
                ))}
              </ul>
              <hr />
              <div className="d-flex justify-content-between mb-1">
                <span>Subtotal</span>
                <span>₹{subtotal.toFixed(2)}</span>
              </div>
              {discount > 0 && (
                <div className="d-flex justify-content-between text-success mb-1">
                  <span>Discount ({couponPreview.code})</span>
                  <span>-₹{discount.toFixed(2)}</span>
                </div>
              )}
              <div className="d-flex justify-content-between fw-bold fs-5 mt-2">
                <span>Total (Server Verified)</span>
                <span>₹{finalTotal.toFixed(2)}</span>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
