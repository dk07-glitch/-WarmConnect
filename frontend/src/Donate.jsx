
import { useState } from "react";
import { publicDemoMode, DEMO_CITIES } from "./publicDemo.js";
import { addDonation, ITEMS } from "./storage.js";

const initialForm = {
  name: "",
  city: "",
  pincode: "",
  item: "Blankets",
  quantity: 1,
  condition: "New",
  delivery: "Pickup required",
  notes: "",
};

export default function Donate({ navigate }) {
  const [form, setForm] = useState({ ...initialForm });
  const [success, setSuccess] = useState(null);
  const [error, setError] = useState("");
  const [submitting, setSubmitting] = useState(false);

  function handleChange(event) {
    const { name, value } = event.target;

    setForm((previous) => ({
      ...previous,
      [name]: value,
    }));

    setError("");
    setSuccess(null);
  }

  async function handleSubmit(event) {
    event.preventDefault();
    if (submitting) return;
    setError("");
    setSuccess(null);

    if ((!publicDemoMode && !form.name.trim()) || !form.city.trim()) {
      setError("Please choose a city and enter the donor name if required.");
      return;
    }

    if (!/^[1-9][0-9]{5}$/.test(form.pincode)) {
      setError("Please enter a valid 6-digit Indian PIN code.");
      return;
    }

    const quantity = Number(form.quantity);

    if (!Number.isInteger(quantity) || quantity < 1) {
      setError("Quantity must be a positive whole number.");
      return;
    }

    setSubmitting(true);
    try {
      const donation = await addDonation({
        ...form,
        name: form.name.trim(),
        city: form.city.trim(),
        notes: form.notes.trim(),
        quantity,
      });

      setSuccess(donation);
      setForm({ ...initialForm });

      window.scrollTo({ top: 0, behavior: "smooth" });
    } catch (err) {
      console.error(err);
      setError(err.message || "Unable to save. Please try again.");
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <section className="page-section">
      <div className="page-heading">
        <span className="section-label">GIVE WARMTH</span>

        <h1>Make a Donation</h1>

        <p>
          Your unused winter essentials could help someone
          face the cold with dignity.
        </p>
      </div>

      <div className="form-layout">
        <div className="form-card">
          <h2>Donation Details</h2>

          <p className="muted">
            {publicDemoMode && "Shared public demo: your fictional entry will be visible to everyone. A demo name is generated automatically. "}
            Complete the form to register your contribution.
          </p>

          {success && (
            <div className="alert alert-success" role="status">
              <strong>✓ Donation registered successfully!</strong>

              <p>
                {success.quantity} {success.item} registered.
              </p>

              <button
                className="text-button"
                onClick={() => navigate("dashboard")}
              >
                View dashboard →
              </button>
            </div>
          )}

          {error && (
            <div className="alert alert-error" role="alert">
              {error}
            </div>
          )}

          <form onSubmit={handleSubmit}>
            <div className="form-grid">
              {!publicDemoMode && (
              <label>
                Donor Name *
                <input
                  name="name"
                  value={form.name}
                  onChange={handleChange}
                  placeholder="Example: Demo Donor"
                  maxLength={100}
                  required
                />
              </label>
              )}

              <label>
                City *
                {publicDemoMode ? <select name="city" value={form.city} onChange={handleChange} required>
                  <option value="">Choose demo city</option>
                  {DEMO_CITIES.map(city => <option key={city}>{city}</option>)}
                </select> : (
                <input
                  name="city"
                  value={form.city}
                  onChange={handleChange}
                  placeholder="Example: Coimbatore"
                  maxLength={100}
                  required
                /> 
                )}
              </label>

              <label>
                PIN Code *
                <input
                  name="pincode"
                  value={form.pincode}
                  onChange={handleChange}
                  placeholder="641001"
                  inputMode="numeric"
                  maxLength={6}
                  pattern="[1-9][0-9]{5}"
                  required
                />
              </label>

              <label>
                Item Category *
                <select
                  name="item"
                  value={form.item}
                  onChange={handleChange}
                >
                  {ITEMS.map((item) => (
                    <option key={item}>{item}</option>
                  ))}
                </select>
              </label>

              <label>
                Quantity *
                <input
                  type="number"
                  name="quantity"
                  value={form.quantity}
                  onChange={handleChange}
                  min="1"
                  step="1"
                  required
                />
              </label>

              <label>
                Item Condition *
                <select
                  name="condition"
                  value={form.condition}
                  onChange={handleChange}
                >
                  <option>New</option>
                  <option>Like New</option>
                  <option>Good - Used</option>
                </select>
              </label>

              <label className="full-width">
                Delivery Preference *
                <select
                  name="delivery"
                  value={form.delivery}
                  onChange={handleChange}
                >
                  <option>Pickup required</option>
                  <option>Self drop-off</option>
                </select>
              </label>

              {!publicDemoMode && (
              <label className="full-width">
                Additional Notes
                <textarea
                  name="notes"
                  value={form.notes}
                  onChange={handleChange}
                  placeholder="Fictional notes only; no contact details"
                  rows="4"
                  maxLength={500}
                />
              </label>
              )}
            </div>

            <button
              className="btn btn-primary submit-button"
              type="submit"
              disabled={submitting}
            >
              {submitting ? "Saving…" : "Register Donation →"}
            </button>
          </form>
        </div>

        <aside className="info-card">
          <div className="large-icon">🎁</div>

          <h2>Donation Guidelines</h2>

          <ul>
            <li>Donate clean and usable winter essentials.</li>
            <li>Provide the correct quantity and condition.</li>
            <li>Use a demo city and sample PIN code.</li>
            <li>Avoid donating damaged or unusable items.</li>
          </ul>

          <div className="info-note">
            <strong>What happens next?</strong>

            <p>
              Your donation is registered as pending.
              The matching engine will recommend suitable
              organizations after backend integration.
            </p>
          </div>
        </aside>
      </div>
    </section>
  );
}

