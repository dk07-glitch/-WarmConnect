
import React from "react";
import {
  getDonations,
  getRequests,
  getDashboardStats,
  ITEMS,
} from "./storage.js";

export default function Dashboard({ navigate }) {
  const donations = getDonations();
  const requests = getRequests();
  const stats = getDashboardStats();

  const cards = [
    {
      icon: "🎁",
      title: "Total Donations",
      value: stats.totalDonations,
    },
    {
      icon: "📦",
      title: "Items Offered",
      value: stats.totalItems,
    },
    {
      icon: "🏠",
      title: "NGO Requests",
      value: stats.totalRequests,
    },
    {
      icon: "📋",
      title: "Resource Shortage",
      value: stats.totalShortage,
    },
    {
      icon: "👥",
      title: "Reported Beneficiaries",
      value: stats.beneficiaries,
    },
    {
      icon: "⚠️",
      title: "Critical Requests",
      value: stats.criticalRequests,
    },
  ];

  const categories = ITEMS.map((item) => ({
    item,
    supply: donations
      .filter((donation) => donation.item === item)
      .reduce(
        (sum, donation) => sum + (Number(donation.quantity) || 0),
        0
      ),

    demand: requests
      .filter((request) => request.item === item)
      .reduce(
        (sum, request) => sum + (Number(request.shortage) || 0),
        0
      ),
  }));

  const maxValue = Math.max(
    1,
    ...categories.flatMap((category) => [
      category.supply,
      category.demand,
    ])
  );

  return (
    <section className="page-section">
      <div className="page-heading">
        <span className="section-label">RELIEF ANALYTICS</span>

        <h1>Impact Dashboard</h1>

        <p>
          Monitor donations, resource demand and relief
          requirements.
        </p>

        <span className="small-tag">
          Local prototype data
        </span>
      </div>

      <div className="dashboard-grid">
        {cards.map((card) => (
          <article className="metric-card" key={card.title}>
            <div className="metric-icon">{card.icon}</div>

            <span>{card.title}</span>

            <strong>{card.value}</strong>
          </article>
        ))}
      </div>

      <div className="dashboard-panel">
        <h2>Resource Supply vs Shortage</h2>

        <p className="muted">
          Registered donation quantities compared with
          reported resource shortages.
        </p>

        <div className="chart-legend">
          <span>
            <i className="legend-dot supply-dot"></i>
            Donations
          </span>

          <span>
            <i className="legend-dot demand-dot"></i>
            Shortage
          </span>
        </div>

        <div className="bar-chart">
          {categories.map((category) => (
            <div className="chart-row" key={category.item}>
              <strong>{category.item}</strong>

              <div className="chart-track-group">
                <div className="bar-line">
                  <div className="bar-track">
                    <div
                      className="bar-fill supply-bar"
                      style={{
                        width: `${(category.supply / maxValue) * 100}%`,
                      }}
                    />
                  </div>

                  <span>{category.supply}</span>
                </div>

                <div className="bar-line">
                  <div className="bar-track">
                    <div
                      className="bar-fill demand-bar"
                      style={{
                        width: `${(category.demand / maxValue) * 100}%`,
                      }}
                    />
                  </div>

                  <span>{category.demand}</span>
                </div>
              </div>
            </div>
          ))}
        </div>
      </div>

      <div className="dashboard-panel">
        <div className="panel-heading">
          <h2>Recent Donations</h2>

          <button
            className="btn btn-primary"
            onClick={() => navigate("donate")}
          >
            + Add Donation
          </button>
        </div>

        {donations.length === 0 ? (
          <div className="empty-state">
            <span>🎁</span>
            <h3>No donations yet</h3>
            <p>Register a donation to see it here.</p>
          </div>
        ) : (
          <div className="table-wrapper">
            <table>
              <thead>
                <tr>
                  <th>Donor</th>
                  <th>City</th>
                  <th>Item</th>
                  <th>Quantity</th>
                  <th>Condition</th>
                  <th>Status</th>
                </tr>
              </thead>

              <tbody>
                {donations.slice(0, 10).map((donation) => (
                  <tr key={donation.id}>
                    <td>{donation.name}</td>
                    <td>{donation.city}</td>
                    <td>{donation.item}</td>
                    <td>{donation.quantity}</td>
                    <td>{donation.condition}</td>
                    <td>
                      <span className="status pending">
                        {donation.status}
                      </span>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>

      <div className="dashboard-panel">
        <div className="panel-heading">
          <h2>Recent NGO Requests</h2>

          <button
            className="btn btn-primary"
            onClick={() => navigate("request")}
          >
            + Add Request
          </button>
        </div>

        {requests.length === 0 ? (
          <div className="empty-state">
            <span>🏠</span>
            <h3>No requests yet</h3>
            <p>Register an organization request to see it here.</p>
          </div>
        ) : (
          <div className="table-wrapper">
            <table>
              <thead>
                <tr>
                  <th>Organization</th>
                  <th>City</th>
                  <th>Item</th>
                  <th>Required</th>
                  <th>Stock</th>
                  <th>Shortage</th>
                  <th>Urgency</th>
                  <th>Status</th>
                </tr>
              </thead>

              <tbody>
                {requests.slice(0, 10).map((request) => (
                  <tr key={request.id}>
                    <td>{request.organization}</td>
                    <td>{request.city}</td>
                    <td>{request.item}</td>
                    <td>{request.requiredQuantity}</td>
                    <td>{request.availableStock}</td>
                    <td>{request.shortage}</td>

                    <td>
                      <span
                        className={`status ${String(
                          request.urgency
                        ).toLowerCase()}`}
                      >
                        {request.urgency}
                      </span>
                    </td>

                    <td>
                      <span className="status pending">
                        {request.status}
                      </span>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>

      <div className="integration-banner">
        <span>🧠</span>

        <div>
          <h3>Intelligent Matching Engine</h3>

          <p>
            Weather-based matching and allocation
            recommendations will be available after
            backend integration.
          </p>
        </div>
      </div>
    </section>
  );
}
