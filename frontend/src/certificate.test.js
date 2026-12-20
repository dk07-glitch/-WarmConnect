import { test } from "node:test";
import assert from "node:assert/strict";
import { buildCertificatePDF } from "./certificate.js";

test("certificate requires a completed assignment and has a valid PDF cross reference", () => {
  assert.throws(()=>buildCertificatePDF({status:"Assigned"}), /Complete/);
  const a={status:"Completed",certificateId:"WC-DEMO-123456789ABC",completedAt:"2026-12-20T09:00:00Z",
    volunteerName:"Demo Volunteer ABC",activity:"Distribution",quantity:20,item:"Blankets",city:"Coimbatore"};
  const pdf=new TextDecoder().decode(buildCertificatePDF(a));
  assert.ok(pdf.startsWith("%PDF-1.4"));assert.match(pdf,/DEMONSTRATION ONLY/);
  assert.match(pdf,/WC-DEMO-123456789ABC/);
  const offset=Number(pdf.match(/startxref\n(\d+)/)[1]);
  assert.equal(pdf.slice(offset,offset+4),"xref");
  const entries=pdf.slice(offset).split("\n").slice(3,9);
  entries.forEach((entry,i)=>assert.equal(pdf.slice(Number(entry.slice(0,10)),Number(entry.slice(0,10))+7),`${i+1} 0 obj`));
});
