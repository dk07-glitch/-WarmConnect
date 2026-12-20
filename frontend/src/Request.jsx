
import { useState } from "react";
import { publicDemoMode, DEMO_CITIES } from "./publicDemo.js";
import { addRequest, ITEMS } from "./storage.js";

const initialForm = {
  organization: "",
  organizationType: "NGO",
  city: "",
  pincode: "",
  beneficiaries: 1,
  item: "Blankets",
  requiredQuantity: 1,
  availableStock: 0,
  urgency: "Medium",
  notes: "",
};

export default function Request({ navigate }) {
  const [form, setForm] = useState({ ...initialForm });
  const [success, setSuccess] = useState(null);
  const [error, setError] = useState("");
  const [submitting, setSubmitting] = useState(false);

  const shortage = Math.max(
    0,
    Number(form.requiredQuantity) - Number(form.availableStock)
  );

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

    if ((!publicDemoMode && !form.organization.trim()) || !form.city.trim()) {
      setError("Please choose a city and enter the organization name if required.");
      return;
    }

    if (!/^[1-9][0-9]{5}$/.test(form.pincode)) {
      setError("Please enter a valid 6-digit Indian PIN code.");
      return;
    }

    const beneficiaries = Number(form.beneficiaries);
    const requiredQuantity = Number(form.requiredQuantity);
    const availableStock = Number(form.availableStock);

    if (
      !Number.isInteger(beneficiaries) ||
      beneficiaries < 1 ||
      !Number.isInteger(requiredQuantity) ||
      requiredQuantity < 1 ||
      !Number.isInteger(availableStock) ||
      availableStock < 0
    ) {
      setError("Please enter valid whole-number quantities.");
      return;
    }

    if (availableStock >= requiredQuantity) {
      setError(
        "Available stock must be less than the required quantity."
      );
      return;
    }

    setSubmitting(true);
    try {
      const request = await addRequest({
        ...form,
        organization: form.organization.trim(),
        city: form.city.trim(),
        notes: form.notes.trim(),
        beneficiaries,
        requiredQuantity,
        availableStock,
      });

      setSuccess(request);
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
        <span className="section-label">REQUEST RELIEF</span>

        <h1>Request Winter Support</h1>

        <p>
          Register your organization's winter relief requirements
          and resource shortages.
        </p>
      </div>

      <div className="form-layout">
        <div className="form-card">
          <h2>Organization Details</h2>

          <p className="muted">
            {publicDemoMode && "Shared public demo: your fictional entry will be visible to everyone. A demo name is generated automatically. "}
            For NGOs, shelters and community relief organizations.
          </p>

          {success && (
            <div className="alert alert-success" role="status">
              <strong>✓ Request registered successfully!</strong>

              <p>
                Shortage: {success.shortage} {success.item}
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
                Organization Name *
                <input
                  name="organization"
                  value={form.organization}
                  onChange={handleChange}
                  placeholder="Example: Demo Shelter"
                  maxLength={100}
                  required
                />
              </label>
              )}

              <label>
                Organization Type *
                <select
                  name="organizationType"
                  value={form.organizationType}
                  onChange={handleChange}
                >
                  <option>NGO</option>
                  <option>Shelter</option>
                  <option>Community Center</option>
                  <option>Charitable Trust</option>
                </select>
              </label>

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
                  placeholder="Example: Delhi"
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
                  inputMode="numeric"
                  maxLength={6}
                  pattern="[1-9][0-9]{5}"
                  placeholder="110001"
                  required
                />
              </label>

              <label>
                Number of Beneficiaries *
                <input
                  type="number"
                  name="beneficiaries"
                  value={form.beneficiaries}
                  onChange={handleChange}
                  min="1"
                  step="1"
                  required
                />
              </label>

              <label>
                Required Item *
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
                Required Quantity *
                <input
                  type="number"
                  name="requiredQuantity"
                  value={form.requiredQuantity}
                  onChange={handleChange}
                  min="1"
                  step="1"
                  required
                />
              </label>

              <label>
                Available Stock *
                <input
                  type="number"
                  name="availableStock"
                  value={form.availableStock}
                  onChange={handleChange}
                  min="0"
                  step="1"
                  required
                />
              </label>

              <div className="shortage-box full-width">
                <span>Calculated Resource Shortage</span>

                <strong>{shortage} items</strong>
              </div>

              <label className="full-width">
                Urgency Level *
                <select
                  name="urgency"
                  value={form.urgency}
                  onChange={handleChange}
                >
                  <option>Low</option>
                  <option>Medium</option>
                  <option>High</option>
                  <option>Critical</option>
                </select>
              </label>

              {!publicDemoMode && (
              <label className="full-width">
                Additional Information
                <textarea
                  name="notes"
                  value={form.notes}
                  onChange={handleChange}
                  placeholder="Fictional needs only; no personal information"
                  rows="4"
                  maxLength={500}
                />
              </label>
              )}
            </div>

            <button
              type="submit"
              disabled={submitting}
              className="btn btn-primary submit-button"
            >
              {submitting ? "Saving…" : "Submit Request →"}
            </button>
          </form>
        </div>

        <aside className="info-card">
          <div className="large-icon">🏠</div>

          <h2>How Requests Are Prioritized</h2>

          <p>
            The planned intelligent matching engine uses
            four major factors.
          </p>

          <div className="factor">
            <span>Weather severity</span>
            <strong>35%</strong>
          </div>

          <div className="factor">
            <span>Resource shortage</span>
            <strong>35%</strong>
          </div>

          <div className="factor">
            <span>Urgency</span>
            <strong>20%</strong>
          </div>

          <div className="factor">
            <span>Distance</span>
            <strong>10%</strong>
          </div>

          <div className="info-note">
            <strong>Important</strong>

            <p>
              Provide accurate stock and requirement details
              for effective resource allocation.
            </p>
          </div>
        </aside>
      </div>
    </section>
  );
}

