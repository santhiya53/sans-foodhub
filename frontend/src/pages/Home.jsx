import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import apiClient from "../api/client";
import FoodCard from "../components/FoodCard";

export default function Home() {
  const [items, setItems] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    apiClient
      .get("/api/menu")
      .then((res) => setItems(res.data.slice(0, 18)))
      .catch(() => setError("Could not load menu items. Please try again."))
      .finally(() => setLoading(false));
  }, []);

  return (
    <div>
      {/* Hero Carousel (fixed responsive height & object-fit: cover) */}
      <div id="heroCarousel" className="carousel slide" data-bs-ride="carousel">
        <div className="carousel-indicators">
          <button
            type="button"
            data-bs-target="#heroCarousel"
            data-bs-slide-to="0"
            className="active"
            aria-current="true"
            aria-label="Slide 1"
          />
          <button
            type="button"
            data-bs-target="#heroCarousel"
            data-bs-slide-to="1"
            aria-label="Slide 2"
          />
          <button
            type="button"
            data-bs-target="#heroCarousel"
            data-bs-slide-to="2"
            aria-label="Slide 3"
          />
        </div>
        <div className="carousel-inner">
          <div className="carousel-item active">
            <img
              src="/images/image444.jpg"
              alt="Freshly cooked burgers and snacks"
              className="d-block w-100 hero-carousel-img"
            />
          </div>
          <div className="carousel-item">
            <img
              src="/images/image222.avif"
              alt="Hot meals delivered fast"
              className="d-block w-100 hero-carousel-img"
            />
          </div>
          <div className="carousel-item">
            <img
              src="/images/image333.jpg"
              alt="Delicious platters and beverages"
              className="d-block w-100 hero-carousel-img"
            />
          </div>
        </div>
        <button
          className="carousel-control-prev"
          type="button"
          data-bs-target="#heroCarousel"
          data-bs-slide="prev"
        >
          <span className="carousel-control-prev-icon" aria-hidden="true" />
          <span className="visually-hidden">Previous</span>
        </button>
        <button
          className="carousel-control-next"
          type="button"
          data-bs-target="#heroCarousel"
          data-bs-slide="next"
        >
          <span className="carousel-control-next-icon" aria-hidden="true" />
          <span className="visually-hidden">Next</span>
        </button>
      </div>

      {/* Our Products Section */}
      <section id="products" className="py-5">
        <div className="container">
          <div className="d-flex flex-wrap justify-content-between align-items-center mb-4">
            <h2
              className="fw-bold mb-0"
              style={{ fontSize: "30px", letterSpacing: "1px", textTransform: "uppercase" }}
            >
              Our Products
            </h2>
            <Link to="/menu" className="btn btn-outline-primary btn-sm">
              View Full Menu &amp; Filters
            </Link>
          </div>

          {loading && (
            <div className="text-center py-5">
              <div className="spinner-border text-primary" role="status" />
              <p className="text-muted mt-2">Loading delicious dishes...</p>
            </div>
          )}

          {error && <div className="alert alert-danger">{error}</div>}

          {!loading && !error && (
            <div className="row g-3">
              {items.map((item) => (
                <div key={item.id} className="col-6 col-sm-4 col-md-3 col-lg-2">
                  <FoodCard item={item} />
                </div>
              ))}
            </div>
          )}
        </div>
      </section>

      {/* About Section (rewritten for food ordering) */}
      <section id="about-section" className="py-5 bg-white border-top">
        <div className="container">
          <div className="row align-items-center g-4">
            <div className="col-md-5 text-center">
              <img
                src="/images/ss.webp"
                alt="San's FoodHub kitchen"
                className="img-fluid rounded shadow"
                style={{ maxWidth: "280px", height: "280px", objectFit: "cover" }}
              />
            </div>

            <div className="col-md-7">
              <h2 className="fw-bold mb-3 text-primary">About San&apos;s FoodHub</h2>
              <p className="text-muted fs-6">
                Welcome to <strong>San&apos;s FoodHub</strong> &mdash; your go-to online food
                ordering destination! From sizzling burgers and crispy fried chicken to aromatic
                biryani, creamy pasta, and chilled mojitos, we prepare every order fresh.
              </p>
              <p className="text-muted fs-6">
                Our mission is simple: restaurant-quality food delivered hot and fast right to your
                doorstep with transparent pricing and easy online ordering.
              </p>
              <Link to="/menu" className="btn btn-primary px-4 py-2 rounded-pill">
                Explore Menu
              </Link>
            </div>
          </div>
        </div>
      </section>
    </div>
  );
}
