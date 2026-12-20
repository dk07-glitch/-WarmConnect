
import { useEffect, useState } from "react";
import Donate from "./Donate.jsx";
import Request from "./Request.jsx";
import Dashboard from "./Dashboard.jsx";
import Matching from "./Matching.jsx";
import { cloudMode, getDashboardStats, loadCloudData } from "./storage.js";
import { publicDemoMode } from "./publicDemo.js";
import About from "./About.jsx";
import { Volunteers, Coordination } from "./Coordination.jsx";
import "./App.css";

function Home({ navigate, showStats = true }) {
  const stats = getDashboardStats();

  return (
    <>
      <section className="hero">
        <div className="hero-content">
          <span className="eyebrow">
            WINTER RELIEF • COMMUNITY IMPACT
          </span>

          <h1>
            Share Warmth.
            <br />
            <span>Change Lives.</span>
          </h1>

          <p>
            Connecting generous donors with NGOs and shelters
            to deliver winter essentials where they are needed most.
          </p>

          <div className="hero-buttons">
            <button
              className="btn btn-gold"
              onClick={() => navigate("donate")}
            >
              Donate Now →
            </button>

            <button
              className="btn btn-outline-light"
              onClick={() => navigate("request")}
            >
              Request Support
            </button>
          </div>

          <div className="hero-tags">
            <span>✓ Weather-aware design</span>
            <span>✓ Community focused</span>
            <span>✓ AWS-ready architecture</span>
          </div>
        </div>

        <div className="hero-visual">
          <div className="hero-symbol">🧣</div>

          <h2>Every donation matters.</h2>

          <p>
            A small act of kindness can make a big difference.
          </p>

          <div className="hero-item-icons">
            <span>🧥</span>
            <span>🧤</span>
            <span>🧦</span>
          </div>
        </div>
      </section>

      {showStats && <section className="stats-strip">
        <div>
          <strong>{stats.totalDonations}</strong>
          <span>Donations Registered</span>
        </div>

        <div>
          <strong>{stats.totalItems}</strong>
          <span>Items Offered</span>
        </div>

        <div>
          <strong>{stats.organizations}</strong>
          <span>Organizations Registered</span>
        </div>

        <div>
          <strong>{stats.beneficiaries}</strong>
          <span>Reported Beneficiaries</span>
        </div>
      </section>}

      <section className="section">
        <div className="section-heading">
          <span className="section-label">OUR MISSION</span>

          <h2>How WarmConnect Works</h2>

          <p>
            Making winter relief more organized,
            transparent and effective.
          </p>
        </div>

        <div className={`feature-grid ${publicDemoMode ? "expanded-feature-grid" : ""}`}>
          <article className="feature-card">
            <div className="feature-icon">🎁</div>
            <h3>Donate Essentials</h3>

            <p>
              Register blankets, jackets, sweaters and other
              winter essentials available for donation.
            </p>

            <button
              className="text-button"
              onClick={() => navigate("donate")}
            >
              Make a donation →
            </button>
          </article>

          <article className="feature-card">
            <div className="feature-icon">🏠</div>
            <h3>Request Support</h3>

            <p>
              NGOs and shelters can register their resource
              requirements, available stock and urgency.
            </p>

            <button
              className="text-button"
              onClick={() => navigate("request")}
            >
              Register a request →
            </button>
          </article>

          <article className="feature-card">
            <div className="feature-icon">🧠</div>
            <h3>Intelligent Matching</h3>

            <p>
              {cloudMode
                ? "Generate AWS recommendations using registered donations, NGO shortages, urgency, location and current weather."
                : "Explore simulated recommendations based on weather, shortages, urgency and location."}
            </p>

            <button
              className="text-button"
              onClick={() => navigate("matching")}
            >
              Explore Smart Matching →
            </button>

            <div style={{ marginTop: "12px" }}>
              <span className="small-tag">
                {cloudMode ? "Live AWS Mode" : "Demo Mode"}
              </span>
            </div>
          </article>

          <article className="feature-card">
            <div className="feature-icon">📊</div>
            <h3>Impact Dashboard</h3>

            <p>
              Monitor registered donations, resource shortages
              and organization requests in one place.
            </p>

            <button
              className="text-button"
              onClick={() => navigate("dashboard")}
            >
              View dashboard →
            </button>
          </article>
          {publicDemoMode && <>
            <article className="feature-card"><div className="feature-icon">🤝</div><h3>Volunteer Network</h3><p>Register skills, availability and capacity for automatically assigned relief activities.</p><button className="text-button" onClick={()=>navigate("volunteers")}>Register volunteer →</button></article>
            <article className="feature-card"><div className="feature-icon">🧩</div><h3>Multi-Agent Coordination</h3><p>Rule-based agents coordinate donations, NGO needs, volunteer tasks and sample completion certificates.</p><button className="text-button" onClick={()=>navigate("coordination")}>Open AI coordination →</button></article>
          </>}
        </div>
      </section>

      <section className="mission-banner">
        <h2>Be someone's reason to stay warm.</h2>

        <p>
          Together, we can build a more compassionate winter.
        </p>

        <button
          className="btn btn-gold"
          onClick={() => navigate("donate")}
        >
          Get Involved
        </button>
      </section>
    </>
  );
}

export default function App() {
  const [page, setPage] = useState("home");
  const [menuOpen, setMenuOpen] = useState(false);
  const [cloudStatus, setCloudStatus] = useState(cloudMode ? "loading" : "ready");
  const [cloudError, setCloudError] = useState("");
  const [retry, setRetry] = useState(0);

  useEffect(() => {
    if (!cloudMode) return;
    let active = true;
    loadCloudData().then(() => {
      if (active) setCloudStatus("ready");
    }).catch((error) => {
      if (active) {
        setCloudError(error.message);
        setCloudStatus("error");
      }
    });
    return () => { active = false; };
  }, [retry]);

  function navigate(nextPage) {
    setPage(nextPage);
    setMenuOpen(false);
    if (publicDemoMode && ["home", "dashboard", "matching"].includes(nextPage)) {
      setCloudStatus("loading");
      setRetry(n => n + 1);
    }

    window.scrollTo({
      top: 0,
      behavior: "smooth",
    });
  }

  const navigation = [
    { id: "home", label: "Home" },
    { id: "donate", label: "Donate" },
    { id: "request", label: "Request Support" },
    { id: "matching", label: "Smart Matching" },
    { id: "dashboard", label: "Dashboard" },
    ...(publicDemoMode ? [{ id: "volunteers", label: "Volunteers" }, { id: "coordination", label: "AI Coordination" }] : []),
    { id: "about", label: "About" },
  ];

  return (
    <div className="app">
      <header className="navbar">
        <button
          className="brand"
          onClick={() => navigate("home")}
        >
          <span className="brand-icon">❄</span>

          <span>
            Warm<span className="brand-accent">Connect</span>
            <small>WINTER RELIEF NETWORK</small>
          </span>
        </button>

        <button
          className="menu-toggle"
          aria-label="Toggle navigation"
          aria-expanded={menuOpen}
          onClick={() => setMenuOpen(!menuOpen)}
        >
          ☰
        </button>

        <nav className={`nav-links ${menuOpen ? "open" : ""}`}>
          {navigation.map((nav) => (
            <button
              key={nav.id}
              className={page === nav.id ? "active" : ""}
              aria-current={page === nav.id ? "page" : undefined}
              onClick={() => navigate(nav.id)}
            >
              {nav.label}
            </button>
          ))}
        </nav>

        <button
          className="btn btn-primary nav-donate"
          onClick={() => navigate("donate")}
        >
          Give Warmth ♡
        </button>
      </header>

      <main className="main-content">
        {cloudMode && !["about","volunteers","coordination"].includes(page) && (
          <section className="section" style={{ paddingTop: "16px", paddingBottom: "16px" }}>
            <span className="small-tag">{publicDemoMode ? "AWS shared public demo · no login needed · all records are visible to visitors" : "Private AWS demo · fictional data only"}</span>
            {cloudStatus === "loading" && <p role="status">Connecting to AWS…</p>}
            {cloudStatus === "error" && (
              <div className="alert alert-error" role="alert">
                <p>Cloud connection failed: {cloudError}</p>
                <button className="btn btn-primary" onClick={() => {
                  setCloudStatus("loading");
                  setRetry((n) => n + 1);
                }}>Retry</button>
              </div>
            )}
          </section>
        )}
        {page === "about" && <About navigate={navigate} />}
        {publicDemoMode && page === "volunteers" && <Volunteers navigate={navigate} />}
        {publicDemoMode && page === "coordination" && <Coordination navigate={navigate} />}
        {page === "home" && cloudStatus !== "ready" && <Home navigate={navigate} showStats={false} />}
        {cloudStatus === "ready" && <>
        {page === "home" && (
          <Home navigate={navigate} />
        )}

        {page === "donate" && (
          <Donate navigate={navigate} />
        )}

        {page === "request" && (
          <Request navigate={navigate} />
        )}

        {page === "matching" && (
          <Matching navigate={navigate} />
        )}

        {page === "dashboard" && (
          <Dashboard navigate={navigate} />
        )}
        </>}
      </main>

      <footer className="footer">
        <div>
          <h3>❄ WarmConnect</h3>
          <p>Technology for a warmer world.</p>
        </div>

        <div>
          <p>AWS Winter Hacks Project</p>
          <small>
            Prototype • Intelligent Winter Relief System
          </small>
        </div>

        <div>
          <small>© 2026 WarmConnect Team</small>
        </div>
      </footer>
    </div>
  );
}

