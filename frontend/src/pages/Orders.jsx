import { useEffect, useState } from "react";
import { Link, useLocation } from "react-router-dom";
import apiClient from "../api/client";

const STATUS_BADGE = {
  Placed: "bg-primary",
  Preparing: "bg-warning text-dark",
  "Out for delivery": "bg-info text-dark",
  Delivered: "bg-success",
  Cancelled: "bg-danger",
};

export default function Orders() {
  const [orders, setOrders] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const location = useLocation();
  const orderSuccess = location.state?.orderSuccess;

  const fetchOrders = () => {
    setLoading(true);
    apiClient
      .get("/api/orders")
      .then((res) => setOrders(res.data))
      .catch(() => setError("Could not load your orders."))
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    fetchOrders();
  }, []);

  const handleCancel = async (orderId) => {
    try {
      await apiClient.patch(`/api/orders/${orderId}/cancel`);
      fetchOrders();
    } catch (err) {
      alert(err.response?.data?.detail || "Could not cancel order.");
    }
  };

  return (
    <div className="container py-5">
      <div className="d-flex justify-content-between align-items-center mb-4">
        <h1 className="fw-bold mb-0">My Orders</h1>
        <button className="btn btn-outline-secondary btn-sm" onClick={fetchOrders}>
          Refresh Status
        </button>
      </div>

      {orderSuccess && (
        <div className="alert alert-success">
          Order placed successfully! You can track its live status below.
        </div>
      )}
      {error && <div className="alert alert-danger">{error}</div>}

      {loading && (
        <div className="text-center py-5">
          <div className="spinner-border text-primary" role="status" />
        </div>
      )}

      {!loading && !error && orders.length === 0 && (
        <div className="card shadow-sm border-0 text-center p-5">
          <h4 className="fw-bold mb-2">No orders yet</h4>
          <p className="text-muted mb-3">Once you place an order, it will appear here.</p>
          <div>
            <Link to="/menu" className="btn btn-primary">
              Explore Menu
            </Link>
          </div>
        </div>
      )}

      <div className="d-flex flex-column gap-3">
        {orders.map((order) => (
          <div key={order.id} className="card shadow-sm border-0">
            <div className="card-header bg-white d-flex flex-wrap justify-content-between align-items-center gap-2">
              <div>
                <span className="fw-bold me-2">Order #{order.id}</span>
                <span className="text-muted small">
                  {new Date(order.created_at).toLocaleString()}
                </span>
              </div>
              <div className="d-flex align-items-center gap-2">
                <span className={`badge ${STATUS_BADGE[order.status] || "bg-secondary"}`}>
                  {order.status}
                </span>
                <span className="badge bg-light text-dark border">{order.payment_status}</span>
              </div>
            </div>

            <div className="card-body">
              <ul className="list-unstyled mb-3">
                {order.items.map((it) => (
                  <li key={it.id} className="d-flex justify-content-between small mb-1">
                    <span>
                      {it.item_name} &times; {it.quantity}
                    </span>
                    <span>₹{(Number(it.unit_price) * it.quantity).toFixed(2)}</span>
                  </li>
                ))}
              </ul>

              <div className="d-flex flex-wrap justify-content-between align-items-center border-top pt-3 gap-2">
                <div className="small text-muted">
                  <div>
                    <strong>Deliver to:</strong> {order.delivery_address} ({order.phone})
                  </div>
                  {order.coupon_code && (
                    <div className="text-success">
                      Coupon <strong>{order.coupon_code}</strong> saved ₹
                      {Number(order.discount_amount).toFixed(2)}
                    </div>
                  )}
                </div>

                <div className="d-flex align-items-center gap-3">
                  <span className="fw-bold fs-5 text-success">
                    Total: ₹{Number(order.total_amount).toFixed(2)}
                  </span>
                  {order.status === "Placed" && (
                    <button
                      className="btn btn-outline-danger btn-sm"
                      onClick={() => handleCancel(order.id)}
                    >
                      Cancel Order
                    </button>
                  )}
                </div>
              </div>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
