import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import apiClient from "../../api/client";

const EMPTY_FORM = {
  name: "",
  description: "",
  price: "",
  category_id: "",
  is_available: true,
  image_url: "",
};

export default function AdminMenu() {
  const [items, setItems] = useState([]);
  const [categories, setCategories] = useState([]);
  const [loading, setLoading] = useState(true);
  const [form, setForm] = useState(EMPTY_FORM);
  const [imageFile, setImageFile] = useState(null);
  const [editingId, setEditingId] = useState(null);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");

  const loadData = async () => {
    setLoading(true);
    try {
      const [menuRes, catRes] = await Promise.all([
        apiClient.get("/api/menu"),
        apiClient.get("/api/categories"),
      ]);
      setItems(menuRes.data);
      setCategories(catRes.data);
      if (!form.category_id && catRes.data.length > 0) {
        setForm((prev) => ({ ...prev, category_id: String(catRes.data[0].id) }));
      }
    } catch {
      setError("Failed to load menu items.");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadData();
  }, []);

  const resetForm = () => {
    setEditingId(null);
    setImageFile(null);
    setForm({
      ...EMPTY_FORM,
      category_id: categories[0] ? String(categories[0].id) : "",
    });
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setSaving(true);
    setError("");
    setSuccess("");

    const data = new FormData();
    data.append("name", form.name);
    data.append("description", form.description);
    data.append("price", form.price);
    data.append("category_id", form.category_id);
    data.append("is_available", String(form.is_available));
    if (form.image_url) data.append("image_url", form.image_url);
    if (imageFile) data.append("image", imageFile);

    try {
      if (editingId) {
        await apiClient.put(`/api/admin/menu/${editingId}`, data);
        setSuccess("Food item updated!");
      } else {
        await apiClient.post("/api/admin/menu", data);
        setSuccess("New food item added!");
      }
      resetForm();
      await loadData();
    } catch (err) {
      setError(err.response?.data?.detail || "Could not save food item.");
    } finally {
      setSaving(false);
    }
  };

  const startEdit = (item) => {
    setEditingId(item.id);
    setImageFile(null);
    setForm({
      name: item.name,
      description: item.description,
      price: String(item.price),
      category_id: String(item.category_id || (categories[0]?.id ?? "")),
      is_available: item.is_available,
      image_url: item.image_url,
    });
    window.scrollTo({ top: 0, behavior: "smooth" });
  };

  const toggleStock = async (item) => {
    const data = new FormData();
    data.append("is_available", String(!item.is_available));
    try {
      await apiClient.put(`/api/admin/menu/${item.id}`, data);
      await loadData();
    } catch {
      setError("Could not update stock status.");
    }
  };

  const handleDelete = async (itemId) => {
    if (!window.confirm("Delete this food item permanently?")) return;
    try {
      await apiClient.delete(`/api/admin/menu/${itemId}`);
      await loadData();
    } catch {
      setError("Could not delete item.");
    }
  };

  return (
    <div className="container py-5">
      <div className="d-flex flex-wrap justify-content-between align-items-center mb-4 gap-2">
        <h1 className="fw-bold mb-0">Manage Menu</h1>
        <div className="d-flex gap-2">
          <Link to="/admin" className="btn btn-outline-secondary btn-sm">
            Dashboard
          </Link>
          <Link to="/admin/orders" className="btn btn-dark btn-sm">
            Manage Orders
          </Link>
        </div>
      </div>

      {error && <div className="alert alert-danger">{error}</div>}
      {success && <div className="alert alert-success">{success}</div>}

      {/* Add / Edit Form */}
      <div className="card shadow-sm border-0 mb-4">
        <div className="card-header bg-white fw-bold">
          {editingId ? `Edit Item #${editingId}` : "Add New Food Item"}
        </div>
        <div className="card-body">
          <form onSubmit={handleSubmit} className="row g-3">
            <div className="col-md-4">
              <label className="form-label">Name</label>
              <input
                type="text"
                className="form-control"
                required
                minLength={2}
                value={form.name}
                onChange={(e) => setForm({ ...form, name: e.target.value })}
              />
            </div>
            <div className="col-md-3">
              <label className="form-label">Price (₹)</label>
              <input
                type="number"
                step="0.01"
                min="1"
                className="form-control"
                required
                value={form.price}
                onChange={(e) => setForm({ ...form, price: e.target.value })}
              />
            </div>
            <div className="col-md-3">
              <label className="form-label">Category</label>
              <select
                className="form-select"
                required
                value={form.category_id}
                onChange={(e) => setForm({ ...form, category_id: e.target.value })}
              >
                {categories.map((cat) => (
                  <option key={cat.id} value={cat.id}>
                    {cat.name}
                  </option>
                ))}
              </select>
            </div>
            <div className="col-md-2 d-flex align-items-end">
              <div className="form-check mb-2">
                <input
                  className="form-check-input"
                  type="checkbox"
                  id="isAvailable"
                  checked={form.is_available}
                  onChange={(e) => setForm({ ...form, is_available: e.target.checked })}
                />
                <label className="form-check-label" htmlFor="isAvailable">
                  In Stock
                </label>
              </div>
            </div>

            <div className="col-md-6">
              <label className="form-label">Description</label>
              <input
                type="text"
                className="form-control"
                value={form.description}
                onChange={(e) => setForm({ ...form, description: e.target.value })}
              />
            </div>
            <div className="col-md-3">
              <label className="form-label">Upload Image (Supabase Storage)</label>
              <input
                type="file"
                className="form-control"
                accept=".jpg,.jpeg,.png,.webp,.avif"
                onChange={(e) => setImageFile(e.target.files?.[0] || null)}
              />
            </div>
            <div className="col-md-3">
              <label className="form-label">Or Image URL</label>
              <input
                type="text"
                className="form-control"
                placeholder="/images/tt1.jpg"
                value={form.image_url}
                onChange={(e) => setForm({ ...form, image_url: e.target.value })}
              />
            </div>

            <div className="col-12 d-flex gap-2">
              <button type="submit" className="btn btn-primary" disabled={saving}>
                {saving ? "Saving..." : editingId ? "Update Item" : "Add Item"}
              </button>
              {editingId && (
                <button type="button" className="btn btn-outline-secondary" onClick={resetForm}>
                  Cancel Edit
                </button>
              )}
            </div>
          </form>
        </div>
      </div>

      {/* Menu Table */}
      <div className="card shadow-sm border-0">
        <div className="card-body">
          {loading ? (
            <div className="text-center py-4">
              <div className="spinner-border text-primary" role="status" />
            </div>
          ) : (
            <div className="table-responsive">
              <table className="table table-hover align-middle mb-0">
                <thead>
                  <tr>
                    <th>Image</th>
                    <th>Name</th>
                    <th>Category</th>
                    <th>Price</th>
                    <th>Stock</th>
                    <th className="text-end">Actions</th>
                  </tr>
                </thead>
                <tbody>
                  {items.map((item) => (
                    <tr key={item.id}>
                      <td>
                        <img
                          src={item.image_url || "/images/tt1.jpg"}
                          alt={item.name}
                          width="48"
                          height="48"
                          className="rounded object-fit-cover"
                        />
                      </td>
                      <td className="fw-semibold">{item.name}</td>
                      <td>{item.category?.name || "-"}</td>
                      <td>₹{Number(item.price).toFixed(0)}</td>
                      <td>
                        <button
                          className={`btn btn-sm ${
                            item.is_available ? "btn-outline-success" : "btn-outline-danger"
                          }`}
                          onClick={() => toggleStock(item)}
                        >
                          {item.is_available ? "In Stock" : "Out of Stock"}
                        </button>
                      </td>
                      <td className="text-end">
                        <button
                          className="btn btn-outline-primary btn-sm me-2"
                          onClick={() => startEdit(item)}
                        >
                          Edit
                        </button>
                        <button
                          className="btn btn-outline-danger btn-sm"
                          onClick={() => handleDelete(item.id)}
                        >
                          Delete
                        </button>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
