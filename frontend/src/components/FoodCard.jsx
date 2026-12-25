import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";
import { useCart } from "../context/CartContext";

export default function FoodCard({ item }) {
  const { user } = useAuth();
  const { addToCart } = useCart();
  const navigate = useNavigate();
  const [adding, setAdding] = useState(false);
  const [feedback, setFeedback] = useState("");

  const handleAdd = async () => {
    if (!user) {
      navigate("/login", { state: { message: "Please log in to add items to your cart." } });
      return;
    }
    setAdding(true);
    setFeedback("");
    try {
      await addToCart(item.id, 1);
      setFeedback("Added!");
      setTimeout(() => setFeedback(""), 1500);
    } catch (err) {
      setFeedback(err.response?.data?.detail || "Could not add");
    } finally {
      setAdding(false);
    }
  };

  return (
    <div className="card h-100 shadow-sm border-0 food-card">
      <div className="position-relative">
        <img
          src={item.image_url || "/images/tt1.jpg"}
          className="food-card-img"
          alt={item.name}
          onError={(e) => {
            e.currentTarget.src = "/images/tt1.jpg";
          }}
        />
        {!item.is_available && (
          <span className="badge bg-danger position-absolute top-0 end-0 m-2">Out of Stock</span>
        )}
        {item.category && (
          <span className="badge bg-dark bg-opacity-75 position-absolute top-0 start-0 m-2">
            {item.category.name}
          </span>
        )}
      </div>

      <div className="card-body d-flex flex-column text-center">
        <h5 className="card-title fs-6 fw-bold mb-1">{item.name}</h5>
        <p className="card-text text-muted small flex-grow-1 mb-2">{item.description}</p>
        <p className="fw-bold text-success fs-5 mb-2">₹{Number(item.price).toFixed(0)}</p>

        <button
          type="button"
          className={`btn btn-sm w-100 ${
            feedback === "Added!"
              ? "btn-success"
              : item.is_available
                ? "btn-primary"
                : "btn-secondary"
          }`}
          disabled={!item.is_available || adding}
          onClick={handleAdd}
        >
          {!item.is_available
            ? "Out of Stock"
            : adding
              ? "Adding..."
              : feedback || "Add to Cart"}
        </button>
      </div>
    </div>
  );
}
