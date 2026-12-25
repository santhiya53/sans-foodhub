import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";
import { useCart } from "../context/CartContext";

export default function Cart() {
  const { user } = useAuth();
  const { cart, cartLoading, updateQuantity, removeFromCart } = useCart();
  const [busyId, setBusyId] = useState(null);
  const [error, setError] = useState("");
  const navigate = useNavigate();

  if (!user) {
    return (
      <div className="container py-5 text-center">
        <div className="card shadow-sm border-0 mx-auto p-4" style={{ maxWidth: "480px" }}>
          <h3 className="fw-bold mb-2">Your Cart</h3>
          <p className="text-muted mb-3">Please log in to view and manage your cart.</p>
          <Link to="/login" className="btn btn-primary">
            Login to Continue
          </Link>
        </div>
      </div>
    );
  }

  const handleQty = async (item, delta) => {
    const nextQty = item.quantity + delta;
    setBusyId(item.id);
    setError("");
    try {
      if (nextQty <= 0) {
        await removeFromCart(item.id);
      } else {
        await updateQuantity(item.id, nextQty);
      }
    } catch (err) {
      setError(err.response?.data?.detail || "Could not update cart.");
    } finally {
      setBusyId(null);
    }
  };

  const handleRemove = async (id) => {
    setBusyId(id);
    setError("");
    try {
      await removeFromCart(id);
    } catch (err) {
      setError(err.response?.data?.detail || "Could not remove item.");
    } finally {
      setBusyId(null);
    }
  };

  return (
    <div className="container py-5">
      <h1 className="fw-bold mb-4">Your Cart</h1>

      {error && <div className="alert alert-danger">{error}</div>}

      {cartLoading && (
        <div className="text-center py-5">
          <div className="spinner-border text-primary" role="status" />
        </div>
      )}

      {!cartLoading && cart.items.length === 0 && (
        <div className="card shadow-sm border-0 text-center p-5">
          <h4 className="fw-bold mb-2">Your cart is empty</h4>
          <p className="text-muted mb-3">Add some delicious dishes from our menu!</p>
          <div>
            <Link to="/menu" className="btn btn-primary">
              Browse Menu
            </Link>
          </div>
        </div>
      )}

      {!cartLoading && cart.items.length > 0 && (
        <div className="row g-4">
          <div className="col-lg-8">
            <div className="card shadow-sm border-0">
              <div className="list-group list-group-flush">
                {cart.items.map((item) => (
                  <div
                    key={item.id}
                    className="list-group-item d-flex flex-wrap align-items-center justify-content-between gap-3 py-3"
                  >
                    <div className="d-flex align-items-center gap-3">
                      <img
                        src={item.food_item.image_url || "/images/tt1.jpg"}
                        alt={item.food_item.name}
                        width="72"
                        height="72"
                        className="rounded object-fit-cover"
                      />
                      <div>
                        <h6 className="fw-bold mb-1">{item.food_item.name}</h6>
                        <span className="text-muted small">
                          ₹{Number(item.food_item.price).toFixed(0)} each
                        </span>
                      </div>
                    </div>

                    <div className="d-flex align-items-center gap-2">
                      <button
                        className="btn btn-outline-secondary btn-sm"
                        disabled={busyId === item.id}
                        onClick={() => handleQty(item, -1)}
                      >
                        -
                      </button>
                      <span className="fw-bold px-2">{item.quantity}</span>
                      <button
                        className="btn btn-outline-secondary btn-sm"
                        disabled={busyId === item.id || item.quantity >= 20}
                        onClick={() => handleQty(item, 1)}
                      >
                        +
                      </button>
                    </div>

                    <div className="d-flex align-items-center gap-3">
                      <span className="fw-bold text-success">
                        ₹{Number(item.line_total).toFixed(2)}
                      </span>
                      <button
                        className="btn btn-outline-danger btn-sm"
                        disabled={busyId === item.id}
                        onClick={() => handleRemove(item.id)}
                      >
                        Remove
                      </button>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          </div>

          <div className="col-lg-4">
            <div className="card shadow-sm border-0">
              <div className="card-body">
                <h5 className="fw-bold mb-3">Order Summary</h5>
                <div className="d-flex justify-content-between mb-2">
                  <span>Items ({cart.total_items})</span>
                  <span>₹{Number(cart.subtotal).toFixed(2)}</span>
                </div>
                <div className="d-flex justify-content-between mb-3 text-muted small">
                  <span>Delivery</span>
                  <span className="text-success fw-semibold">Free</span>
                </div>
                <hr />
                <div className="d-flex justify-content-between fw-bold fs-5 mb-3">
                  <span>Subtotal</span>
                  <span>₹{Number(cart.subtotal).toFixed(2)}</span>
                </div>
                <button
                  className="btn btn-primary w-100"
                  onClick={() => navigate("/checkout")}
                >
                  Proceed to Checkout
                </button>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
