import { useEffect, useState } from "react";
import { api } from "./api.js";
import { DEMO_CITIES } from "./publicDemo.js";
import { downloadCertificate } from "./certificate.js";
import "./Coordination.css";

const SKILLS = ["Packing", "Transport", "Distribution", "Inventory", "Communication"];
const SHIFTS = ["Morning", "Afternoon", "Evening"];
const initial = {city:"Coimbatore", skills:["Distribution"], availability:["Morning"], capacity:1};

function useBoard() {
  const [board,setBoard] = useState(null);
  const [busy,setBusy] = useState(false);
  const [error,setError] = useState("");
  const [message,setMessage] = useState("");
  useEffect(()=>{
    let active = true;
    api("/coordination").then(v=>{if(active)setBoard(v);}).catch(e=>{if(active)setError(e.message);});
    return ()=>{active=false;};
  },[]);
  async function refresh() {
    setBusy(true); setError(""); setMessage("");
    try { setBoard(await api("/coordination")); }
    catch (e) { setError(e.message); }
    finally { setBusy(false); }
  }
  async function action(path,payload,success) {
    if (busy) return;
    setBusy(true);setError("");setMessage("");
    try {
      const result = await api("/coordination/"+path,"POST",payload);
      setBoard(result.board);
      setMessage(success(result));
    } catch(e) {setError(e.message);}
    finally {setBusy(false);}
  }
  return {board,busy,error,message,refresh,action};
}

function BoardState({error,message,busy,refresh,board}) {
  return <>
    {error && <div className="alert alert-error" role="alert">{error} <button className="text-button" disabled={busy} onClick={refresh}>Refresh board →</button></div>}
    {message && <div className="alert alert-success" role="status">{message}</div>}
    {!board && !error && <p role="status">Loading AWS coordination board…</p>}
  </>;
}

function ChoiceSet({label,options,selected,onChange}) {
  return <fieldset className="coord-fieldset"><legend>{label}</legend><div className="coord-choices">
    {options.map(opt=><label key={opt} className={selected.includes(opt)?"coord-choice checked":"coord-choice"}>
      <input type="checkbox" checked={selected.includes(opt)} onChange={e=>onChange(e.target.checked?[...selected,opt]:selected.filter(x=>x!==opt))}/>{opt}
    </label>)}
  </div></fieldset>;
}

export function Volunteers({navigate}) {
  const state = useBoard();
  const {board,busy,action,refresh} = state;
  const [form,setForm] = useState(initial);
  const volunteers = board?.volunteers || [];
  const available = volunteers.filter(v=>v.workload<v.capacity).length;
  const update = (key,value)=>setForm(f=>({...f,[key]:value}));
  function submit(e) {
    e.preventDefault();
    action("volunteers",form,r=>`${r.volunteer.name} registered successfully.`);
  }
  return <section className="page-section coord-page">
    <div className="page-heading"><span className="section-label">VOLUNTEER NETWORK</span>
      <h1>Volunteer Registration</h1>
      <p>Register your skills and availability for automatic demo relief assignments.</p>
    </div>
    <div className="coord-metrics">
      <div className="metric-card"><span>Demo volunteers</span><strong>{volunteers.length}</strong></div>
      <div className="metric-card"><span>Spare capacity</span><strong>{available}</strong></div>
      <div className="metric-card"><span>Completed activities</span><strong>{board?.assignments.filter(a=>a.status==="Completed").length || 0}</strong></div>
    </div>
    <BoardState {...state}/>
    <div className="coord-layout">
      <article className="form-card">
        <h2>Join the volunteer network</h2>
        <p className="muted">Shared fictional demo. A volunteer alias is generated automatically; no personal or contact information is collected.</p>
        <form onSubmit={submit} className="coord-form">
          <label>Service city<select value={form.city} onChange={e=>update("city",e.target.value)}>{DEMO_CITIES.map(c=><option key={c}>{c}</option>)}</select></label>
          <ChoiceSet label="Skills" options={SKILLS} selected={form.skills} onChange={v=>update("skills",v)}/>
          <ChoiceSet label="Available shifts" options={SHIFTS} selected={form.availability} onChange={v=>update("availability",v)}/>
          <label>Maximum active assignments<select value={form.capacity} onChange={e=>update("capacity",Number(e.target.value))}>{[1,2,3].map(n=><option key={n} value={n}>{n}</option>)}</select></label>
          <button type="submit" className="btn btn-primary" disabled={busy||!board||!form.skills.length||!form.availability.length}>{busy?"Working…":"Register Volunteer →"}</button>
        </form>
      </article>
      <aside className="info-card"><h2>How automatic assignment works</h2><ul>
        <li>Match the relief activity to a volunteer's registered skill.</li>
        <li>Check city and available shift.</li>
        <li>Prioritize volunteers with the lowest relative workload and spare capacity.</li>
        <li>Completion releases capacity and enables a demo certificate.</li>
      </ul><button className="btn btn-primary" onClick={()=>navigate("coordination")}>Open AI Coordination →</button></aside>
    </div>
    <div className="coord-section-heading"><h2>Volunteer roster</h2><button className="btn btn-outline" onClick={refresh} disabled={busy}>Refresh</button></div>
    {volunteers.length===0 ? <div className="feature-card"><p>No volunteers registered yet.</p></div> : <div className="coord-cards">{volunteers.map(v=><article className="feature-card coord-volunteer" key={v.id}>
      <div className="coord-card-top"><h3>{v.name}</h3><span className={v.workload<v.capacity?"coord-status good":"coord-status"}>{v.workload<v.capacity?"Available":"At capacity"}</span></div>
      <p>{v.city} · {v.availability.join(", ")}</p><div className="coord-skill-tags">{v.skills.map(s=><span key={s}>{s}</span>)}</div>
      <div className="coord-load"><strong>Workload: {v.workload}/{v.capacity}</strong><span>{v.completed} completed</span></div>
      <progress value={v.workload} max={v.capacity} aria-label={`Active workload for ${v.name}`}/>
    </article>)}</div>}
  </section>;
}

const AGENTS = [
  ["Supply Agent","Checks remaining item quantities and prevents duplicate simulated allocations."],
  ["Needs & Weather Agent","Ranks matching NGO shortages using urgency, need and live city-level weather."],
  ["Volunteer Agent","Filters by city, required skill, shift and spare capacity; balances workload."],
  ["Coordination Supervisor","Commits valid tasks atomically and tracks completed activities."],
];

export function Coordination({navigate}) {
  const state = useBoard();
  const {board,busy,action,refresh} = state;
  const [donationId,setDonationId] = useState("");
  const [skill,setSkill] = useState("Distribution");
  const [shift,setShift] = useState("Morning");
  const available = (board?.donations || []).filter(d=>d.remainingQuantity>0);
  const selected = available.find(d=>d.id===donationId) || available[0];
  const tasks = board?.assignments || [];
  const completed = tasks.filter(a=>a.status==="Completed");
  const plan = board?.lastPlan;
  const trace = plan?.trace;
  function assign(e) {e.preventDefault();if(selected)action("assign",{donationId:selected.id,skill,shift},r=>r.plan.message);}
  function complete(id) {action("complete",{assignmentId:id},()=> "Demo activity marked completed. Sample certificate is ready.");}
  return <section className="page-section coord-page">
    <div className="page-heading"><span className="section-label">HUMANITARIAN COORDINATION</span><h1>Multi-Agent AI Coordination</h1><p>Four specialized rule-based agents coordinate relief donations, NGO needs and volunteer assignments on AWS. No generative AI model is used.</p></div>
    <div className="coord-agent-grid">{AGENTS.map(([name,detail],i)=><article className="feature-card coord-agent" key={name}>
      <span className="coord-agent-mark" aria-hidden="true">{["📦","❄","🤝","✓"][i]}</span>
      <h3>{name}</h3><p>{detail}</p>
    </article>)}</div>
    <BoardState {...state}/>
    <div className="coord-layout">
      <article className="form-card"><h2>Run automated coordination</h2><p className="muted">Select a donation, shift and coordination activity. Agents automatically choose matching NGOs and eligible volunteers.</p>
        <form className="coord-form" onSubmit={assign}>
          <label>Available donation<select value={selected?.id||""} onChange={e=>setDonationId(e.target.value)} disabled={!available.length}>
            {!available.length&&<option value="">No unallocated donations</option>}
            {available.map(d=><option key={d.id} value={d.id}>{d.item} · {d.remainingQuantity} remaining · {d.city} · {d.name}</option>)}
          </select></label>
          <label>Required volunteer skill<select value={skill} onChange={e=>setSkill(e.target.value)}>{SKILLS.map(s=><option key={s}>{s}</option>)}</select></label>
          <label>Activity shift<select value={shift} onChange={e=>setShift(e.target.value)}>{SHIFTS.map(s=><option key={s}>{s}</option>)}</select></label>
          <button className="btn btn-primary" type="submit" disabled={busy||!selected}>{busy?"Coordinating…":"Auto-assign Volunteers →"}</button>
        </form>
        {!available.length&&<button className="text-button" onClick={()=>navigate("donate")}>Register a donation →</button>}
        <button className="text-button" onClick={()=>navigate("volunteers")}>Register volunteers →</button>
      </article>
      <aside className="info-card coord-trace"><h2>Agent decision trace</h2>
        {trace ? trace.map((agent,i)=><div className="coord-trace-row" key={agent.agent}><span className="coord-trace-dot">{i+1}</span><div><strong>{agent.agent}</strong><p>{agent.status} · {agent.detail}</p>{agent.weather&&<small>{agent.weather.status==="available"?`Live weather: ${agent.weather.temperature}°C`:"Weather unavailable or not needed"}</small>}</div></div>)
          : <p>Run coordination to view actual agent outputs and assignment reasoning.</p>}
      </aside>
    </div>
    <div className="coord-metrics">
      <div className="metric-card"><span>Assigned tasks</span><strong>{tasks.filter(a=>a.status==="Assigned").length}</strong></div>
      <div className="metric-card"><span>Completed demo tasks</span><strong>{completed.length}</strong></div>
      <div className="metric-card"><span>Items in demo plans</span><strong>{tasks.reduce((sum,a)=>sum+a.quantity,0)}</strong></div>
    </div>
    <div className="coord-section-heading"><h2>Volunteer assignments & certificates</h2><button className="btn btn-outline" disabled={busy} onClick={refresh}>Refresh</button></div>
    <p className="muted coord-demo-warning">Public simulation only. Any visitor can simulate completion. Sample certificates are not official proof of volunteering.</p>
    {!tasks.length ? <div className="feature-card"><p>No assignments yet. Run coordination to generate tasks.</p></div> : <div className="coord-cards">{tasks.map(a=><article className="feature-card coord-task" key={a.id}>
      <div className="coord-card-top"><h3>{a.activity}</h3><span className={a.status==="Completed"?"coord-status good":"coord-status"}>{a.status}</span></div>
      <p><strong>{a.volunteerName}</strong><br/>{a.organization} · {a.city} · {a.shift}</p>
      <p>{a.quantity} {a.item} · {a.urgency} priority · Score {a.priorityScore}/100</p><p className="coord-task-reason">{a.reason}</p>
      {a.status==="Completed" ? <button className="btn btn-primary" onClick={()=>downloadCertificate(a)}>Download Sample Certificate (PDF)</button>
        : <button className="btn btn-primary" disabled={busy} onClick={()=>complete(a.id)}>Simulate Activity Completion</button>}
    </article>)}</div>}
  </section>;
}
