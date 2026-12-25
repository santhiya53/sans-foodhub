import { Link } from "react-router-dom";

export default function Footer() {
  return (
    <footer className="bg-dark text-light pt-5 pb-3 mt-auto">
      <div className="container">
        <div className="row">
          <div className="col-md-4 mb-4">
            <h4 className="fw-bold text-white">San&apos;s FoodHub</h4>
            <p className="text-light opacity-75">
              Freshly prepared meals, crispy snacks, and chilled drinks delivered hot to your
              doorstep. Order online in seconds — every bite matters!
            </p>
          </div>

          <div className="col-md-4 mb-4">
            <h5 className="fw-bold text-white">Quick Links</h5>
            <ul className="list-unstyled d-flex flex-column gap-1">
              <li>
                <Link to="/" className="footer-link">
                  Home
                </Link>
              </li>
              <li>
                <Link to="/menu" className="footer-link">
                  Menu
                </Link>
              </li>
              <li>
                <Link to="/offers" className="footer-link">
                  Offers &amp; Coupons
                </Link>
              </li>
              <li>
                <Link to="/contact" className="footer-link">
                  Contact Us
                </Link>
              </li>
              <li>
                <Link to="/admin/login" className="footer-link">
                  Admin Portal
                </Link>
              </li>
            </ul>
          </div>

          <div className="col-md-4 mb-4">
            <h5 className="fw-bold text-white">Contact Us</h5>
            <p className="text-light opacity-75 mb-1">Tamil Nadu, India</p>
            <p className="text-light opacity-75 mb-1">+91 98765 43210</p>
            <p className="text-light opacity-75 mb-0">support@sansfoodhub.com</p>
          </div>
        </div>

        <hr className="border-secondary" />

        <div className="text-center text-light opacity-75 small">
          &copy; {new Date().getFullYear()} <strong>San&apos;s FoodHub</strong> &mdash; All Rights
          Reserved
        </div>
      </div>
    </footer>
  );
}
