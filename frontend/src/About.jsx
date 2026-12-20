import { projectTeam } from "./team.js";

const workflow = [
  ["Register a donation", "Donors enter available winter essentials, quantities and location."],
  ["Describe a need", "NGOs and shelters record shortages, urgency and the people they support."],
  ["Match resources", "The matching engine ranks eligible requests based on urgency, shortage and current city-level weather."],
  ["Understand impact", "The dashboard summarizes registered items and needs; recommendations help plan distribution."],
];

const services = [
  ["AWS Amplify Hosting", "Hosts the React web application securely over HTTPS."],
  ["Amazon API Gateway", "Receives requests from the web application."],
  ["AWS Lambda", "Validates records and runs the matching algorithm."],
  ["Amazon DynamoDB", "Stores donation and request records in the AWS cloud."],
  ["Amazon CloudWatch", "Monitors application operations and errors."],
  ["Open-Meteo", "Supplies current city-level weather data to inform prioritization."],
];

export default function About({ navigate }) {
  return (
    <>
      <section className="about-hero">
        <div className="about-hero-copy">
          <span className="eyebrow">AWS WINTER HACKS 2026</span>
          <h1>About Warm<span>Connect.</span></h1>
          <p>A cloud-powered winter relief platform designed to make essential donations easier to coordinate, especially when cold weather creates urgent needs.</p>
          <button className="btn btn-gold" onClick={() => navigate("donate")}>Explore the demo →</button>
        </div>
        <div className="about-hero-art" aria-hidden="true">
          <span>❄</span>
          <div className="about-art-label">Warmth, delivered where it matters.</div>
        </div>
      </section>
      <section className="section">
        <div className="about-mission">
          <div>
            <span className="section-label">THE CHALLENGE</span>
            <h2>Winter essentials should reach the people who need them most.</h2>
          </div>
          <p>Donors often have useful resources while shelters face uneven shortages. WarmConnect brings donation availability and relief requests together, helping coordinators consider urgency, need and weather rather than matching on a first-come basis alone.</p>
        </div>
        <div className="section-heading"><h2>How the system works</h2></div>
        <div className="about-workflow">
          {workflow.map(([title, description], index) => (
            <article className="feature-card" key={title}>
              <span className="about-step">{index + 1}</span>
              <h3>{title}</h3>
              <p>{description}</p>
            </article>
          ))}
        </div>
      </section>
      <section className="section about-tech-section">
        <div className="section-heading">
          <span className="section-label">ARCHITECTURE</span>
          <h2>Built with AWS</h2>
          <p>From browser requests to cloud storage and intelligent recommendations.</p>
        </div>
        <div className="about-architecture" aria-label="Architecture: React frontend, API Gateway, Lambda, DynamoDB">
          {["React · Amplify", "API Gateway", "AWS Lambda", "DynamoDB"].map((label, i) => (
            <div className="about-arch-node" key={label}>
              {i > 0 && <span className="about-arch-arrow" aria-hidden="true">→</span>}
              <span>{label}</span>
            </div>
          ))}
        </div>
        <div className="about-service-grid">
          {services.map(([name, description]) => (
            <article key={name} className="about-service"><h3>{name}</h3><p>{description}</p></article>
          ))}
        </div>
      </section>
      <section className="section">
        <div className="section-heading">
          <span className="section-label">PROJECT TEAM</span>
          <h2>{projectTeam.teamName || "Meet the team"}</h2>
          {[projectTeam.college, projectTeam.department, projectTeam.year].filter(Boolean).length > 0 &&
            <p>{[projectTeam.college, projectTeam.department, projectTeam.year].filter(Boolean).join(" · ")}</p>}
        </div>
        <div className="about-team-grid">
          {projectTeam.members.map((member) => (
            <article className="about-member feature-card" key={member.role}>
              <div className="about-member-avatar" aria-hidden="true">{member.name ? member.name.split(/\s+/).slice(0, 2).map(word => word[0].toUpperCase()).join("") : "❄"}</div>
              <h3>{member.name || member.role}</h3>
              {member.name && <div className="about-member-role">{member.role}</div>}
              <p>{member.contribution}</p>
            </article>
          ))}
        </div>
        <aside className="about-demo-note">
          <h3>Hackathon prototype</h3>
          <p>WarmConnect demonstrates the proposed relief coordination workflow using a shared public board of fictional records. Recommendations do not reserve, transport or guarantee distribution of donations. Donor and organization labels are generated automatically. No real personal details are needed.</p>
        </aside>
      </section>
    </>
  );
}
