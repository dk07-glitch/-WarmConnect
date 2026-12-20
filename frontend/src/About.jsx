import { projectTeam } from "./team.js";
import { publicDemoMode } from "./publicDemo.js";

const workflow = [
  ["Register a donation", "Donors enter available winter essentials, quantities and location."],
  ["Describe a need", "NGOs and shelters record shortages, urgency and the people they support."],
  ["Match resources", "The matching engine ranks eligible requests based on urgency, shortage and current city-level weather."],
  ["Understand impact", "The dashboard summarizes registered items and needs; recommendations help plan distribution."],
  ...(publicDemoMode ? [["Coordinate volunteers", "The rule-based Supply, Needs & Weather, Volunteer and Supervisor agents automatically select valid assignments."], ["Recognize activities", "When a shared demo task is marked completed, a sample participation certificate becomes downloadable."]] : []),
];

const services = [
  ["AWS Amplify Hosting", "Hosts the React web application securely over HTTPS."],
  ["Amazon API Gateway", "Receives requests from the web application."],
  ["AWS Lambda", "Validates records, runs matching and orchestrates four specialized rule-based coordination agents."],
  ["Amazon DynamoDB", "Stores donation, request, volunteer and simulated assignment records in the AWS cloud."],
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
              <div className="about-member-links">
                {member.linkedin && (
                  <a className="about-profile-link linkedin" href={member.linkedin} target="_blank" rel="noopener noreferrer" aria-label={`${member.name} on LinkedIn (opens in new tab)`}>
                    <span className="linkedin-mark" aria-hidden="true">in</span>
                    LinkedIn
                  </a>
                )}
                {member.github && (
                  <a className="about-profile-link github" href={member.github} target="_blank" rel="noopener noreferrer" aria-label={`${member.name} on GitHub (opens in new tab)`}>
                    <svg aria-hidden="true" viewBox="0 0 24 24" fill="currentColor" width="18" height="18">
                      <path d="M12 .75a11.25 11.25 0 0 0-3.56 21.92c.56.1.77-.24.77-.54v-2.1c-3.13.68-3.79-1.33-3.79-1.33-.51-1.3-1.25-1.65-1.25-1.65-1.02-.7.08-.69.08-.69 1.13.08 1.72 1.15 1.72 1.15 1 .72 2.98.51 3.33.39.1-.73.39-1.23.71-1.51-2.5-.29-5.12-1.25-5.12-5.56 0-1.23.44-2.23 1.15-3.02-.12-.29-.5-1.43.11-2.98 0 0 .94-.3 3.1 1.15a10.8 10.8 0 0 1 5.65 0c2.15-1.45 3.09-1.15 3.09-1.15.62 1.55.23 2.69.12 2.98.72.79 1.15 1.79 1.15 3.02 0 4.32-2.63 5.27-5.13 5.55.4.35.77 1.04.77 2.1v3.65c0 .3.2.65.78.54A11.25 11.25 0 0 0 12 .75Z" />
                    </svg>
                    GitHub
                  </a>
                )}
              </div>
            </article>
          ))}
        </div>
        <aside className="about-demo-note">
          <h3>Hackathon prototype</h3>
          <p>WarmConnect demonstrates the proposed relief coordination workflow using a shared public board of fictional records. Recommendations do not reserve, transport or guarantee distribution of donations. Donor and organization labels are generated automatically. No real personal details are needed. The coordination system uses deterministic rules, not a generative AI model. Sample certificates are demonstration-only and not verified service credentials.</p>
        </aside>
      </section>
    </>
  );
}
