import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import apiClient from "../../api/client";

const STATUSES = ["Placed", "Preparing", "Out for delivery", "Delivered", "Cancelled"];

export default function AdminOrders() {
  const [orders, setOrders] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [updatingId, setUpdatingId] = useState(null);

  const loadOrders = () => {
    setLoading(true);
    apiClient
      .get("/api/admin/orders")
      .then((res) => setOrders(res.data))
      .catch(() => setError("Failed to load orders."))
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    loadOrders();
  }, []);

  const handleStatusChange = async (orderId, newStatus) => {
    setUpdatingId(orderId);
    setError("");
    try {
      const res = await apiClient.patch(`/api/admin/orders/${orderId}/status`, {
        status: newStatus,
      });
      setOrders((prev) => prev.map((o) => (o.id === orderId ? res.data : o)));
    } catch (err) {
      setError(err.response?.data?.detail || "Could not update order status.");
    } finally {
      setUpdatingId(null);
    }
  };

  return (
    <div className="container py-5">
      <div className="d-flex flex-wrap justify-content-between align-items-center mb-4 gap-2">
        <h1 className="fw-bold mb-0">Manage Orders</h1>
        <div className="d-flex gap-2">
          <Link to="/admin" className="btn btn-outline-secondary btn-sm">
            Dashboard
          </Link>
          <Link to="/admin/menu" className="btn btn-primary btn-sm">
            Manage Menu
          </Link>
        </div>
      </div>

      {error && <div className="alert alert-danger">{error}</div>}

      {loading ? (
        <div className="text-center py-5">
          <div className="spinner-border text-primary" role="status" />
        </div>
      ) : orders.length === 0 ? (
        <div className="alert alert-info">No customer orders yet.</div>
      ) : (
        <div className="card shadow-sm border-0">
          <div className="card-body">
            <div className="table-responsive">
              <table className="table table-hover align-middle mb-0">
                <thead>
                  <tr>
                    <th>Order #</th>
                    <th>Items</th>
                    <th>Delivery Info</th>
                    <th>Payment</th>
                    <th>Total</th>
                    <th>Status</th>
                  </tr>
                </thead>
                <tbody>
                  {orders.map((order) => (
                    <tr key={order.id}>
                      <td className="fw-bold">
                        #{order.id}
                        <div className="small text-muted fw-normal">
                          {new Date(order.created_at).toLocaleDateString()}
                        </div>
                      </td>
                      <td>
                        <ul className="list-unstyled mb-0 small">
                          {order.items.map((it) => (
                            <li key={it.id}>
                              {it.item_name} &times; {it.quantity}
                            </li>
                          ))}
                        </ul>
                      </td>
                      <td className="small">
                        <div>{order.delivery_address}</div>
                        <div className="text-muted">{order.phone}</div>
                      </td>
                      <td className="small">{order.payment_status}</td>
                      <td className="fw-bold text-success">
                        ₹{Number(order.total_amount).toFixed(2)}
                      </td>
                      <td style={{ minWidth: "180px" }}>
                        <select
                          className="form-select form-select-sm"
                          value={order.status}
                          disabled={updatingId === order.id}
                          onChange={(e) => handleStatusChange(order.id, e.target.value)}
                        >
                          {STATUSES.map((s) => (
                            <option key={s} value={s}>
                              {s}
                            </option>
                          ))}
                        </select>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
