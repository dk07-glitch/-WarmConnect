
import { useEffect, useState } from "react";
import Donate from "./Donate.jsx";
import Request from "./Request.jsx";
import Dashboard from "./Dashboard.jsx";
import Matching from "./Matching.jsx";
import { cloudMode, getDashboardStats, loadCloudData } from "./storage.js";
import { hostedMode, getAccessToken, finishSignIn, signIn, signOut } from "./hostedAuth.js";
import "./App.css";

function Home({ navigate, publicVisitor = false }) {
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

      {!publicVisitor && <section className="stats-strip">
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

        <div className="feature-grid">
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
  const [signedIn, setSignedIn] = useState(() => !hostedMode || Boolean(getAccessToken()));
  const [authReady, setAuthReady] = useState(!hostedMode);
  const [authError, setAuthError] = useState("");
  const [loginPage, setLoginPage] = useState(null);
  const [page, setPage] = useState("home");
  const [menuOpen, setMenuOpen] = useState(false);
  const [cloudStatus, setCloudStatus] = useState(cloudMode ? "loading" : "ready");
  const [cloudError, setCloudError] = useState("");
  const [retry, setRetry] = useState(0);

  useEffect(() => {
    if (!hostedMode) return;
    let active = true;
    finishSignIn().then(next => {
      if (!active) return;
      setSignedIn(Boolean(getAccessToken()));
      if (next) setPage(next);
      setAuthReady(true);
    }).catch(error => {
      if (!active) return;
      setAuthError(error.message);
      setAuthReady(true);
    });
    return () => { active = false; };
  }, []);

  useEffect(() => {
    if (!hostedMode || !signedIn) return;
    const id = window.setInterval(() => {
      if (!getAccessToken()) {
        setSignedIn(false);
        setPage("home");
        setLoginPage(null);
        setAuthError("Your session expired. Please sign in again.");
      }
    }, 5000);
    return () => window.clearInterval(id);
  }, [signedIn]);

  useEffect(() => {
    if (!cloudMode || !authReady || !signedIn) return;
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
  }, [retry, authReady, signedIn]);

  function navigate(nextPage) {
    if (hostedMode && !signedIn && nextPage !== "home") {
      setLoginPage(nextPage);
      setMenuOpen(false);
      window.scrollTo({ top: 0, behavior: "smooth" });
      return;
    }
    setLoginPage(null);
    setPage(nextPage);
    setMenuOpen(false);

    window.scrollTo({
      top: 0,
      behavior: "smooth",
    });
  }

  const login = (next = loginPage || "home", signup = false) => signIn(next, signup).catch(() => setAuthError("Unable to start secure sign-in. Try again."));
  const publicVisitor = hostedMode && !signedIn;

  const navigation = [
    { id: "home", label: "Home" },
    { id: "donate", label: "Donate" },
    { id: "request", label: "Request Support" },
    { id: "matching", label: "Smart Matching" },
    { id: "dashboard", label: "Dashboard" },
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
          onClick={() => hostedMode ? (signedIn ? signOut() : login("home")) : navigate("donate")}
        >
          {hostedMode ? (signedIn ? "Sign Out" : "Sign In") : "Give Warmth ♡"}
        </button>
      </header>

      <main className="main-content">
        {hostedMode && !authReady && <section className="section"><p role="status">Checking your session…</p></section>}
        {hostedMode && authError && <section className="section"><div className="alert alert-error" role="alert">{authError}</div></section>}
        {publicVisitor && authReady && loginPage && <section className="section">
          <div className="feature-card">
            <h2>Sign in to continue</h2>
            <p>Create a free WarmConnect demo account or sign in. Your fictional demo records are private to your account.</p>
            <div className="hero-buttons">
              <button className="btn btn-primary" onClick={() => login(loginPage)}>Sign In</button>
              <button className="btn btn-gold" onClick={() => login(loginPage, true)}>Create Account</button>
              <button className="text-button" onClick={() => navigate("home")}>Back to Home</button>
            </div>
          </div>
        </section>}
        {publicVisitor && authReady && !loginPage && <Home navigate={navigate} publicVisitor />}
        {cloudMode && signedIn && authReady && (
          <section className="section" style={{ paddingTop: "16px", paddingBottom: "16px" }}>
            <span className="small-tag">{hostedMode ? "AWS hosted demo · use fictional data only · records private to your account" : "Private AWS demo · fictional data only"}</span>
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
        {cloudStatus === "ready" && signedIn && authReady && <>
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

