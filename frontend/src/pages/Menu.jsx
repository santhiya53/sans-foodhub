import { useEffect, useState } from "react";
import { useSearchParams } from "react-router-dom";
import apiClient from "../api/client";
import FoodCard from "../components/FoodCard";

export default function Menu() {
  const [searchParams, setSearchParams] = useSearchParams();
  const [items, setItems] = useState([]);
  const [categories, setCategories] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const search = searchParams.get("search") || "";
  const category = searchParams.get("category") || "";
  const sort = searchParams.get("sort") || "";

  const [searchInput, setSearchInput] = useState(search);

  useEffect(() => {
    setSearchInput(search);
  }, [search]);

  useEffect(() => {
    apiClient
      .get("/api/categories")
      .then((res) => setCategories(res.data))
      .catch(() => {});
  }, []);

  useEffect(() => {
    setLoading(true);
    setError("");
    const params = {};
    if (search) params.search = search;
    if (category) params.category = category;
    if (sort) params.sort = sort;

    apiClient
      .get("/api/menu", { params })
      .then((res) => setItems(res.data))
      .catch(() => setError("Failed to load menu items."))
      .finally(() => setLoading(false));
  }, [search, category, sort]);

  const updateParam = (key, value) => {
    const next = new URLSearchParams(searchParams);
    if (value) {
      next.set(key, value);
    } else {
      next.delete(key);
    }
    setSearchParams(next);
  };

  const handleSearchSubmit = (e) => {
    e.preventDefault();
    updateParam("search", searchInput.trim());
  };

  const clearFilters = () => {
    setSearchInput("");
    setSearchParams({});
  };

  return (
    <div className="container py-5">
      <div className="d-flex flex-wrap justify-content-between align-items-center mb-4 gap-2">
        <div>
          <h1 className="fw-bold mb-1">Our Menu</h1>
          <p className="text-muted mb-0">
            Browse freshly prepared dishes, filter by category, or sort by price.
          </p>
        </div>
        {(search || category || sort) && (
          <button className="btn btn-outline-secondary btn-sm" onClick={clearFilters}>
            Clear All Filters
          </button>
        )}
      </div>

      {/* Filter & Search Bar */}
      <div className="card shadow-sm border-0 mb-4">
        <div className="card-body">
          <div className="row g-3 align-items-center">
            <div className="col-md-5">
              <form className="d-flex" onSubmit={handleSearchSubmit}>
                <input
                  type="search"
                  className="form-control me-2"
                  placeholder="Search dishes (e.g. Burger, Biryani, Pasta)..."
                  value={searchInput}
                  onChange={(e) => setSearchInput(e.target.value)}
                />
                <button type="submit" className="btn btn-primary">
                  Search
                </button>
              </form>
            </div>

            <div className="col-md-4">
              <select
                className="form-select"
                aria-label="Filter by category"
                value={category}
                onChange={(e) => updateParam("category", e.target.value)}
              >
                <option value="">All Categories</option>
                {categories.map((cat) => (
                  <option key={cat.id} value={cat.slug}>
                    {cat.name}
                  </option>
                ))}
              </select>
            </div>

            <div className="col-md-3">
              <select
                className="form-select"
                aria-label="Sort by price"
                value={sort}
                onChange={(e) => updateParam("sort", e.target.value)}
              >
                <option value="">Sort: Default</option>
                <option value="price_asc">Price: Low to High</option>
                <option value="price_desc">Price: High to Low</option>
              </select>
            </div>
          </div>
        </div>
      </div>

      {loading && (
        <div className="text-center py-5">
          <div className="spinner-border text-primary" role="status" />
          <p className="text-muted mt-2">Loading menu...</p>
        </div>
      )}

      {error && <div className="alert alert-danger">{error}</div>}

      {!loading && !error && items.length === 0 && (
        <div className="alert alert-info text-center py-4">
          <h5>No dishes found</h5>
          <p className="mb-2">Try a different search term or reset your category filter.</p>
          <button className="btn btn-primary btn-sm" onClick={clearFilters}>
            Show All Dishes
          </button>
        </div>
      )}

      {!loading && !error && items.length > 0 && (
        <div className="row g-3">
          {items.map((item) => (
            <div key={item.id} className="col-6 col-md-4 col-lg-3">
              <FoodCard item={item} />
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
