// Lightweight, dependency-free PDF for completed fictional volunteering activities.
const clean = value => String(value ?? "").replace(/[^\x20-\x7E]/g, "-");
const escapePdf = value => clean(value).replaceAll("\\", "\\\\").replaceAll("(", "\\(").replaceAll(")", "\\)");
export function buildCertificatePDF(assignment) {
  if (assignment.status !== "Completed" || !assignment.certificateId || !assignment.completedAt) {
    throw new Error("Complete the demo activity before downloading a certificate.");
  }
  const lines = [];
  const text = (value, y, size, color = "0.07 0.21 0.16", font = "F1") => {
    const safe = clean(value);
    // Approximate centering for built-in PDF fonts; safe margins accommodate variable width.
    const x = Math.max(55, (842 - safe.length * size * 0.48) / 2);
    lines.push(`BT /${font} ${size} Tf ${color} rg 1 0 0 1 ${x.toFixed(2)} ${y} Tm (${escapePdf(safe)}) Tj ET`);
  };
  lines.push("0.98 0.97 0.94 rg 0 0 842 595 re f", "0.07 0.21 0.16 RG 4 w 24 24 794 547 re S",
    "0.74 0.54 0.20 RG 1.2 w 35 35 772 525 re S", "0.07 0.21 0.16 rg 36 489 770 66 re f");
  text("WARMCONNECT  |  TEAM NEXORA", 519, 20, "1 1 1", "F2");
  text("DEMO CERTIFICATE OF PARTICIPATION", 455, 26, "0.07 0.21 0.16", "F2");
  text("This sample recognizes a simulated volunteering activity by", 408, 14);
  text(assignment.volunteerName, 364, 31, "0.07 0.21 0.16", "F2");
  text(`${assignment.activity}  |  ${assignment.quantity} ${assignment.item}  |  ${assignment.city}`, 317, 17);
  text(`Demo assignment completed: ${clean(assignment.completedAt).slice(0, 10)}  (UTC)`, 282, 13);
  text(`Certificate ID: ${assignment.certificateId}`, 246, 13);
  text("AWS Winter Hacks 2026 - WarmConnect humanitarian coordination prototype", 203, 12);
  lines.push("0.95 0.89 0.75 rg 70 82 702 75 re f");
  text("DEMONSTRATION ONLY - NOT VERIFIED VOLUNTEER SERVICE", 126, 15, "0.33 0.23 0.08", "F2");
  text("Not an official credential or evidence of real-world volunteering.", 102, 12, "0.33 0.23 0.08");
  const stream = lines.join("\n") + "\n";
  const objects = [
    "<< /Type /Catalog /Pages 2 0 R >>",
    "<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
    "<< /Type /Page /Parent 2 0 R /MediaBox [0 0 842 595] /Resources << /Font << /F1 4 0 R /F2 5 0 R >> >> /Contents 6 0 R >>",
    "<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
    "<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold >>",
    `<< /Length ${stream.length} >>\nstream\n${stream}endstream`,
  ];
  let pdf = "%PDF-1.4\n";
  const offsets = [0];
  objects.forEach((obj, i) => { offsets.push(pdf.length); pdf += `${i + 1} 0 obj\n${obj}\nendobj\n`; });
  const xref = pdf.length;
  pdf += `xref\n0 ${offsets.length}\n0000000000 65535 f \n` + offsets.slice(1).map(n=>String(n).padStart(10,"0")+" 00000 n \n").join("");
  pdf += `trailer\n<< /Size ${offsets.length} /Root 1 0 R >>\nstartxref\n${xref}\n%%EOF\n`;
  return new TextEncoder().encode(pdf);
}
export function downloadCertificate(assignment) {
  const blob = new Blob([buildCertificatePDF(assignment)], {type:"application/pdf"});
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = assignment.certificateId + ".pdf";
  document.body.append(a);
  a.click();
  a.remove();
  window.setTimeout(() => URL.revokeObjectURL(url), 1000);
}
