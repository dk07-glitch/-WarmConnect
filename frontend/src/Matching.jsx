
import { useState } from "react";
import {
  getMatchingData,
  getMatchingSummary,
} from "./matchingData.js";
import "./Matching.css";

export default function Matching({ navigate }) {
  const [urgencyFilter, setUrgencyFilter] = useState("All");
  const [sortBy, setSortBy] = useState("priority");

  const data = getMatchingData();
  const summary = getMatchingSummary(data);

  const filteredMatches = data.matches
    .filter(
      (match) =>
        urgencyFilter === "All" ||
        match.urgency === urgencyFilter
    )
    .sort((a, b) => {
      if (sortBy === "distance") {
        return a.distance - b.distance;
      }

      if (sortBy === "shortage") {
        return b.shortage - a.shortage;
      }

      if (sortBy === "temperature") {
        return a.temperature - b.temperature;
      }

      return b.priorityScore - a.priorityScore;
    });

  const metrics = [
    {
      icon: "🏠",
      label: "Matched Organizations",
      value: summary.totalMatches,
    },
    {
      icon: "📦",
      label: "Available Items",
      value: summary.availableItems,
    },
    {
      icon: "🤝",
      label: "Recommended Items",
      value: summary.recommendedItems,
    },
    {
      icon: "📋",
      label: "Remaining Shortage",
      value: summary.remainingShortage,
    },
    {
      icon: "🎯",
      label: "Highest Priority Score",
      value: `${summary.highestScore}/100`,
    },
    {
      icon: "⚠️",
      label: "Critical Requests",
      value: summary.criticalRequests,
    },
  ];

  const allocationPercentage =
    summary.availableItems > 0
      ? Math.min(
          100,
          (summary.recommendedItems /
            summary.availableItems) *
            100
        )
      : 0;

  function getPriorityLabel(score) {
    if (score >= 90) return "Very High Priority";
    if (score >= 75) return "High Priority";
    if (score >= 50) return "Moderate Priority";
    return "Low Priority";
  }

  function getPriorityClass(score) {
    if (score >= 90) return "priority-critical";
    if (score >= 75) return "priority-high";
    if (score >= 50) return "priority-medium";
    return "priority-low";
  }

  return (
    <section className="matching-page">
      {/* Page heading */}

      <div className="matching-heading">
        <div>
          <span className="section-label">
            INTELLIGENT RELIEF SYSTEM
          </span>

          <h1>Smart Matching</h1>

          <p>
            Discover recommended donation allocations
            based on weather conditions, resource
            shortages, urgency and location.
          </p>
        </div>

        <button
          className="btn btn-primary"
          onClick={() => navigate("dashboard")}
        >
          View Dashboard →
        </button>
      </div>

      {/* Demo notification */}

      {data.isDemo && (
        <div className="matching-demo-banner">
          <span className="matching-demo-icon">ℹ️</span>

          <div>
            <strong>Demonstration Mode</strong>

            <p>
              These results use simulated weather,
              priority scores and allocation data.
              Live matching will be enabled after
              backend integration.
            </p>
          </div>
        </div>
      )}

      {/* Summary metrics */}

      <div className="matching-metrics">
        {metrics.map((metric) => (
          <article
            className="matching-metric-card"
            key={metric.label}
          >
            <div className="matching-metric-icon">
              {metric.icon}
            </div>

            <span>{metric.label}</span>

            <strong>{metric.value}</strong>
          </article>
        ))}
      </div>

      {/* Donation details */}

      <div className="matching-donation-panel">
        <div className="matching-panel-heading">
          <div>
            <h2>Selected Donation</h2>

            <p>
              Resource available for recommended
              distribution.
            </p>
          </div>

          <span className="matching-tag">
            {data.isDemo ? "Sample Donation" : "Donation"}
          </span>
        </div>

        <div className="matching-donation-grid">
          <div>
            <span>Donation ID</span>
            <strong>{data.donation.id}</strong>
          </div>

          <div>
            <span>Donor Name</span>
            <strong>{data.donation.name}</strong>
          </div>

          <div>
            <span>Location</span>
            <strong>
              {data.donation.city},{" "}
              {data.donation.pincode}
            </strong>
          </div>

          <div>
            <span>Item Category</span>
            <strong>{data.donation.item}</strong>
          </div>

          <div>
            <span>Available Quantity</span>
            <strong>{data.donation.quantity}</strong>
          </div>

          <div>
            <span>Unassigned Quantity</span>
            <strong>{summary.remainingItems}</strong>
          </div>
        </div>

        <div className="matching-allocation-summary">
          <div className="matching-allocation-label">
            <strong>Recommended Distribution</strong>

            <span>
              {summary.recommendedItems} /{" "}
              {summary.availableItems} items
            </span>
          </div>

          <div
            className="matching-progress-track"
            role="progressbar"
            aria-label="Recommended distribution"
            aria-valuenow={Math.round(
              allocationPercentage
            )}
            aria-valuemin={0}
            aria-valuemax={100}
          >
            <div
              className="matching-progress-fill"
              style={{
                width: `${allocationPercentage}%`,
              }}
            />
          </div>

          <p>
            {allocationPercentage.toFixed(0)}% of the
            available donation is included in these
            recommendations.
          </p>
        </div>
      </div>

      {/* Filters */}

      <div className="matching-results-heading">
        <div>
          <h2>Recommended Organizations</h2>

          <p>
            Showing {filteredMatches.length} of{" "}
            {data.matches.length} organizations
          </p>
        </div>

        <div className="matching-filters">
          <label>
            Filter by Urgency

            <select
              value={urgencyFilter}
              onChange={(event) =>
                setUrgencyFilter(event.target.value)
              }
            >
              <option value="All">All Levels</option>
              <option value="Critical">Critical</option>
              <option value="High">High</option>
              <option value="Medium">Medium</option>
              <option value="Low">Low</option>
            </select>
          </label>

          <label>
            Sort Results

            <select
              value={sortBy}
              onChange={(event) =>
                setSortBy(event.target.value)
              }
            >
              <option value="priority">
                Highest Priority
              </option>

              <option value="distance">
                Nearest Location
              </option>

              <option value="shortage">
                Highest Shortage
              </option>

              <option value="temperature">
                Lowest Temperature
              </option>
            </select>
          </label>

          <button
            className="matching-reset-button"
            onClick={() => {
              setUrgencyFilter("All");
              setSortBy("priority");
            }}
          >
            Reset Filters
          </button>
        </div>
      </div>

      {/* Matching results */}

      {filteredMatches.length === 0 ? (
        <div className="matching-empty">
          <span>🔍</span>

          <h3>No matching organizations found</h3>

          <p>
            Try selecting another urgency level.
          </p>

          <button
            className="btn btn-primary"
            onClick={() => setUrgencyFilter("All")}
          >
            Show All Results
          </button>
        </div>
      ) : (
        <div className="matching-results-grid">
          {filteredMatches.map((match, index) => {
            const remainingShortage = Math.max(
              0,
              match.shortage -
                match.recommendedQuantity
            );

            const coverage =
              match.shortage > 0
                ? Math.min(
                    100,
                    (match.recommendedQuantity /
                      match.shortage) *
                      100
                  )
                : 0;

            return (
              <article
                className="matching-result-card"
                key={match.id}
              >
                <div className="matching-card-top">
                  <span className="matching-rank">
                    Result #{index + 1}
                  </span>

                  <span
                    className={`status ${match.urgency.toLowerCase()}`}
                  >
                    {match.urgency} Urgency
                  </span>
                </div>

                <div className="matching-org-heading">
                  <div>
                    <h3>{match.organization}</h3>

                    <p>
                      {match.organizationType}
                    </p>

                    <p>
                      📍 {match.city}, {match.pincode}
                    </p>
                  </div>

                  <div
                    className={`matching-score ${getPriorityClass(
                      match.priorityScore
                    )}`}
                  >
                    <strong>
                      {match.priorityScore}
                    </strong>

                    <span>/100</span>
                  </div>
                </div>

                <div className="matching-score-label">
                  {getPriorityLabel(
                    match.priorityScore
                  )}
                </div>

                <div className="matching-progress-track">
                  <div
                    className="matching-progress-fill"
                    style={{
                      width: `${Math.max(
                        0,
                        Math.min(
                          100,
                          match.priorityScore
                        )
                      )}%`,
                    }}
                  />
                </div>

                {/* Matching factors */}

                <div className="matching-factor-grid">
                  <div>
                    <span>🌡️ Temperature</span>

                    <strong>
                      {match.temperature}°C
                    </strong>
                  </div>

                  <div>
                    <span>📍 Distance</span>

                    <strong>
                      {match.distance} km
                    </strong>
                  </div>

                  <div>
                    <span>📦 Required Items</span>

                    <strong>
                      {match.requiredQuantity}
                    </strong>
                  </div>

                  <div>
                    <span>🏠 Available Stock</span>

                    <strong>
                      {match.availableStock}
                    </strong>
                  </div>

                  <div>
                    <span>⚠️ Resource Shortage</span>

                    <strong>
                      {match.shortage}
                    </strong>
                  </div>

                  <div>
                    <span>👥 Beneficiaries</span>

                    <strong>
                      {match.beneficiaries}
                    </strong>
                  </div>
                </div>

                {/* Allocation recommendation */}

                <div className="matching-recommendation">
                  <span>Recommended Allocation</span>

                  <strong>
                    {match.recommendedQuantity}{" "}
                    {match.item}
                  </strong>

                  <div className="matching-coverage-label">
                    <span>Shortage Coverage</span>

                    <strong>
                      {coverage.toFixed(0)}%
                    </strong>
                  </div>

                  <div className="matching-progress-track">
                    <div
                      className="matching-progress-fill"
                      style={{
                        width: `${coverage}%`,
                      }}
                    />
                  </div>

                  <p>
                    Remaining shortage:{" "}
                    {remainingShortage} items
                  </p>
                </div>

                {/* Explainable matching */}

                <div className="matching-reason">
                  <strong>
                    🧠 Why this recommendation?
                  </strong>

                  <p>{match.reason}</p>
                </div>

                <div className="matching-card-footer">
                  <span className="matching-tag">
                    {match.status}
                  </span>

                  <small>
                    Not yet allocated
                  </small>
                </div>
              </article>
            );
          })}
        </div>
      )}

      {/* Information */}

      <div className="matching-information">
        <h2>How Smart Matching Works</h2>

        <p>
          The planned matching engine evaluates
          multiple factors to recommend suitable
          relief organizations.
        </p>

        <div className="matching-method-grid">
          <div>
            <span>🌡️</span>
            <h3>Weather Severity</h3>

            <p>
              Colder locations receive greater
              consideration.
            </p>
          </div>

          <div>
            <span>📦</span>
            <h3>Resource Shortage</h3>

            <p>
              Organizations with unmet resource
              requirements are prioritized.
            </p>
          </div>

          <div>
            <span>⚠️</span>
            <h3>Urgency Level</h3>

            <p>
              Critical relief requests receive
              greater consideration.
            </p>
          </div>

          <div>
            <span>📍</span>
            <h3>Location & Distance</h3>

            <p>
              Nearby organizations may reduce
              transportation requirements.
            </p>
          </div>
        </div>

        <p className="matching-disclaimer">
          Recommendations are decision-support
          results only. No donation is reserved,
          dispatched or delivered through this page.
        </p>
      </div>
    </section>
  );
}
