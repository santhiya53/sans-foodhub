import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import apiClient from "../../api/client";

export default function AdminDashboard() {
  const [stats, setStats] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    apiClient
      .get("/api/admin/dashboard")
      .then((res) => setStats(res.data))
      .catch(() => setError("Failed to load dashboard metrics."))
      .finally(() => setLoading(false));
  }, []);

  return (
    <div className="container py-5">
      <div className="d-flex flex-wrap justify-content-between align-items-center mb-4 gap-2">
        <div>
          <h1 className="fw-bold mb-1">Admin Dashboard</h1>
          <p className="text-muted mb-0">Overview of orders, revenue, and top-selling dishes.</p>
        </div>
        <div className="d-flex gap-2">
          <Link to="/admin/menu" className="btn btn-primary btn-sm">
            Manage Menu
          </Link>
          <Link to="/admin/orders" className="btn btn-dark btn-sm">
            Manage Orders
          </Link>
        </div>
      </div>

      {loading && (
        <div className="text-center py-5">
          <div className="spinner-border text-primary" role="status" />
        </div>
      )}

      {error && <div className="alert alert-danger">{error}</div>}

      {stats && (
        <>
          <div className="row g-3 mb-4">
            <div className="col-6 col-md-3">
              <div className="card shadow-sm border-0 bg-primary text-white">
                <div className="card-body">
                  <div className="small opacity-75">Total Orders</div>
                  <div className="fs-2 fw-bold">{stats.total_orders}</div>
                </div>
              </div>
            </div>
            <div className="col-6 col-md-3">
              <div className="card shadow-sm border-0 bg-success text-white">
                <div className="card-body">
                  <div className="small opacity-75">Total Revenue</div>
                  <div className="fs-2 fw-bold">₹{Number(stats.total_revenue).toFixed(0)}</div>
                </div>
              </div>
            </div>
            <div className="col-6 col-md-3">
              <div className="card shadow-sm border-0 bg-warning text-dark">
                <div className="card-body">
                  <div className="small opacity-75">Active / Pending Orders</div>
                  <div className="fs-2 fw-bold">{stats.pending_orders}</div>
                </div>
              </div>
            </div>
            <div className="col-6 col-md-3">
              <div className="card shadow-sm border-0 bg-dark text-white">
                <div className="card-body">
                  <div className="small opacity-75">Menu Items</div>
                  <div className="fs-2 fw-bold">{stats.total_menu_items}</div>
                </div>
              </div>
            </div>
          </div>

          <div className="card shadow-sm border-0">
            <div className="card-header bg-white fw-bold">Top-Selling Items</div>
            <div className="card-body">
              {stats.top_selling_items.length === 0 ? (
                <p className="text-muted mb-0">No sales data yet.</p>
              ) : (
                <div className="table-responsive">
                  <table className="table table-hover align-middle mb-0">
                    <thead>
                      <tr>
                        <th>Dish Name</th>
                        <th>Units Sold</th>
                        <th>Revenue</th>
                      </tr>
                    </thead>
                    <tbody>
                      {stats.top_selling_items.map((row) => (
                        <tr key={row.item_name}>
                          <td className="fw-semibold">{row.item_name}</td>
                          <td>{row.total_quantity}</td>
                          <td className="text-success fw-bold">
                            ₹{Number(row.total_revenue).toFixed(2)}
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              )}
            </div>
          </div>
        </>
      )}
    </div>
  );
}
