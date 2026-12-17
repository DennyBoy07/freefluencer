// Freefluencer popup: search the local dashboard API and show creators.
const API = "http://127.0.0.1:8765";

function creatorRow(r) {
  const c = r.creator;
  const div = document.createElement("div");
  div.className = "result";
  div.innerHTML = `<b>@${c.handle}</b> (${c.platform}) — ${c.display_name}<br>` +
    `<small>${c.niche} · ${c.country} · ${Number(c.followers).toLocaleString()} followers · ` +
    `${c.engagement_rate}% engagement · fit ${r.fit}</small><br>` +
    `<small>email: ${c.email || "—"}</small>`;
  return div;
}

async function runSearch() {
  const q = document.getElementById("q").value.trim();
  const status = document.getElementById("status");
  const results = document.getElementById("results");
  results.innerHTML = "";
  if (!q) { status.textContent = "Type a brief first."; return; }
  status.textContent = "Searching…";
  try {
    const resp = await fetch(`${API}/api/search?q=${encodeURIComponent(q)}`);
    if (!resp.ok) throw new Error(`HTTP ${resp.status}`);
    const data = await resp.json();
    const list = (data.results || []).slice(0, 8);
    status.textContent = list.length ? `${list.length} creators found.` : "No creators found.";
    list.forEach(r => results.appendChild(creatorRow(r)));
  } catch (e) {
    status.textContent = "Dashboard not reachable — run `python -m freefluencer web` first.";
  }
}

document.getElementById("go").addEventListener("click", runSearch);
document.getElementById("q").addEventListener("keydown", e => {
  if (e.key === "Enter") runSearch();
});
