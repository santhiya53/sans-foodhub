import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import apiClient from "../api/client";

export default function Offers() {
  const [offers, setOffers] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [copiedCode, setCopiedCode] = useState("");

  useEffect(() => {
    apiClient
      .get("/api/offers")
      .then((res) => setOffers(res.data))
      .catch(() => setError("Could not load offers right now."))
      .finally(() => setLoading(false));
  }, []);

  const copyCode = (code) => {
    navigator.clipboard?.writeText(code);
    setCopiedCode(code);
    setTimeout(() => setCopiedCode(""), 2000);
  };

  return (
    <div className="container py-5">
      <div className="text-center mb-5">
        <h1 className="fw-bold">Special Offers &amp; Coupons</h1>
        <p className="text-muted">Apply any coupon code at checkout to save on your order.</p>
      </div>

      {loading && (
        <div className="text-center py-4">
          <div className="spinner-border text-primary" role="status" />
        </div>
      )}

      {error && <div className="alert alert-danger">{error}</div>}

      {!loading && !error && offers.length === 0 && (
        <div className="alert alert-info text-center">No active coupons right now. Check back soon!</div>
      )}

      <div className="row g-4">
        {offers.map((offer) => (
          <div key={offer.id} className="col-md-4">
            <div className="card h-100 shadow-sm border-primary border-opacity-25">
              <div className="card-body d-flex flex-column">
                <div className="d-flex justify-content-between align-items-center mb-2">
                  <span className="badge bg-success fs-6">{offer.discount_percent}% OFF</span>
                  <span className="text-muted small">
                    Min order: ₹{Number(offer.min_order_amount).toFixed(0)}
                  </span>
                </div>
                <h4 className="fw-bold text-primary mb-2">{offer.code}</h4>
                <p className="text-muted flex-grow-1">{offer.description}</p>
                <div className="d-flex gap-2">
                  <button
                    className="btn btn-outline-primary btn-sm flex-grow-1"
                    onClick={() => copyCode(offer.code)}
                  >
                    {copiedCode === offer.code ? "Copied!" : "Copy Code"}
                  </button>
                  <Link to="/menu" className="btn btn-primary btn-sm">
                    Order Now
                  </Link>
                </div>
              </div>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
