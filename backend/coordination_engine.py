"""Rule-based multi-agent relief coordination. All actions are demonstration-only."""
from collections import Counter
from datetime import datetime, timezone
from uuid import uuid4

SKILLS = ("Packing", "Transport", "Distribution", "Inventory", "Communication")
SHIFTS = ("Morning", "Afternoon", "Evening")
MAX_VOLUNTEERS = 50
MAX_ASSIGNMENTS = 100
COORD_TTL = 7 * 24 * 60 * 60

def iso_now():
    return datetime.now(timezone.utc).isoformat()

def active_workload(assignments):
    return Counter(a["volunteerId"] for a in assignments if a["status"] == "Assigned")

def choose_volunteer(volunteers, assignments, city, skill, shift):
    """Volunteer Agent: hard skill/location/availability/capacity filters, then fair workload ranking."""
    workload = active_workload(assignments)
    completed = Counter(a["volunteerId"] for a in assignments if a["status"] == "Completed")
    candidates = [v for v in volunteers if v["city"] == city and skill in v["skills"]
                  and shift in v["availability"] and workload[v["id"]] < int(v["capacity"])]
    candidates.sort(key=lambda v: (workload[v["id"]] / int(v["capacity"]),
                                  workload[v["id"]], completed[v["id"]], v["createdAt"], v["id"]))
    return candidates[0] if candidates else None, len(candidates)

def remaining_donations(donations, assignments):
    reserved = Counter()
    for a in assignments:
        reserved[a["donationId"]] += int(a["quantity"])
    return [{**d, "remainingQuantity": max(0, int(d["quantity"]) - reserved[d["id"]])} for d in donations]

def remaining_requests(requests, assignments):
    planned = Counter()
    for a in assignments:
        planned[a["requestId"]] += int(a["quantity"])
    return [{**r, "availableStock": min(int(r["requiredQuantity"]), int(r["availableStock"]) + planned[r["id"]])} for r in requests]

def coordinate(donation_id, skill, shift, donations, requests, volunteers, assignments, now, matcher):
    """Agents share deterministic structured outputs; only supervisor commits a plan."""
    available = next((d for d in remaining_donations(donations, assignments)
                      if d["id"] == donation_id and d["status"] == "Pending"), None)
    if available is None:
        raise ValueError("Donation not found or no longer active")
    remaining = available["remainingQuantity"]
    trace = [{"agent": "Supply Agent", "status": "Ready" if remaining else "No remaining stock",
              "detail": f"{remaining} {available['item']} remain for demo coordination in {available['city']}."}]
    if remaining < 1:
        trace.extend([{"agent":"Needs & Weather Agent","status":"Skipped","detail":"No remaining donation quantity."},
                      {"agent":"Volunteer Agent","status":"Skipped","detail":"No relief task needs assignment."},
                      {"agent":"Coordination Supervisor","status":"No assignment","detail":"Existing simulated allocations are preserved."}])
        return {"assignments": [], "trace": trace, "message": "Donation already fully coordinated."}
    match = matcher({**available, "quantity": remaining}, remaining_requests(requests, assignments))
    weather = match["weather"]
    trace.append({"agent": "Needs & Weather Agent", "status": "Ranked",
                  "detail": f"{match['eligibleRequests']} eligible same-city/item requests, ranked by urgency, shortage and weather.",
                  "weather": weather})
    planned = []
    eligible_count = 0
    for candidate in match["matches"]:
        if len(assignments) + len(planned) >= MAX_ASSIGNMENTS or len(planned) >= 5:
            break
        volunteer, eligible_count = choose_volunteer(volunteers, assignments + planned, available["city"], skill, shift)
        if volunteer is None:
            break
        workload = active_workload(assignments + planned)[volunteer["id"]]
        aid = str(uuid4())
        planned.append({
            "id": aid, "donationId": donation_id, "requestId": candidate["requestId"],
            "volunteerId": volunteer["id"], "volunteerName": volunteer["name"],
            "organization": candidate["organization"], "city": available["city"],
            "item": available["item"], "quantity": int(candidate["recommendedQuantity"]),
            "activity": skill, "shift": shift, "status": "Assigned", "createdAt": iso_now(),
            "expiresAt": now + COORD_TTL, "priorityScore": int(candidate["priorityScore"]),
            "urgency": candidate["urgency"], "workloadBefore": workload,
            "capacity": int(volunteer["capacity"]),
            "reason": f"Same city, {skill} skill, {shift.lower()} availability; workload {workload}/{int(volunteer['capacity'])}.",
        })
    trace.append({"agent":"Volunteer Agent","status":"Matched" if planned else "No eligible volunteer",
                  "detail": f"{len(planned)} assignments selected using required skill, shift, city and lowest relative workload." if planned else
                  f"No available {skill.lower()} volunteer with spare capacity in {available['city']} for the {shift.lower()} shift." if match["matches"] else "No eligible relief request."})
    trace.append({"agent":"Coordination Supervisor","status":"Assigned" if planned else "No assignment",
                  "detail":f"{len(planned)} simulated tasks created; duplicate allocation and capacity limits checked." if planned else "No simulated stock or volunteer capacity changed."})
    message = f"{len(planned)} volunteer task(s) assigned automatically." if planned else (
        "No eligible NGO request for remaining donation." if not match["matches"] else
        "No eligible volunteer. Register a volunteer with the required skill, city and shift or try another shift.")
    return {"assignments": planned, "trace": trace, "message": message}

def complete_assignment(assignment):
    if assignment["status"] == "Completed":
        return assignment
    return {**assignment, "status": "Completed", "completedAt": iso_now(),
            "certificateId": "WC-DEMO-" + assignment["id"].replace("-", "")[:12].upper()}
