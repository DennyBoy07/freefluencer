// Freefluencer content script: on a creator's profile page, show a panel
// with their Freefluencer stats (followers, engagement, niche, public
// email) from the local dashboard API. Works on Instagram, TikTok, YouTube
// and X profile pages. Nothing leaves the machine — the API is local.
(function () {
  const API = "http://127.0.0.1:8765";

  function detectProfile() {
    const host = location.hostname.replace("www.", "");
    const path = location.pathname.replace(/^\/@?/, "").replace(/\/$/, "");
    if (!path || path.includes("/")) return null;
    const handle = path.split("/")[0].split("?")[0];
    const platform = { "instagram.com": "instagram", "tiktok.com": "tiktok",
      "youtube.com": "youtube", "x.com": "x", "twitter.com": "x" }[host];
    if (!platform || !handle) return null;
    return { platform, handle };
  }

  function panel(creator) {
    const el = document.createElement("div");
    el.id = "freefluencer-panel";
    el.innerHTML =
      `<strong>Freefluencer</strong> — @${creator.handle} (${creator.platform})<br>` +
      `${creator.display_name} · ${creator.niche} · ${creator.country}<br>` +
      `${Number(creator.followers).toLocaleString()} followers · ` +
      `${creator.engagement_rate}% engagement · ` +
      `avg ${Number(creator.avg_views).toLocaleString()} views<br>` +
      `email: ${creator.email || "—"}`;
    return el;
  }

  async function inject() {
    if (document.getElementById("freefluencer-panel")) return;
    const profile = detectProfile();
    if (!profile) return;
    try {
      const resp = await fetch(
        `${API}/api/creator-by-handle?platform=${profile.platform}` +
        `&handle=${encodeURIComponent(profile.handle)}`);
      if (!resp.ok) return;
      const data = await resp.json();
      if (!data.creator) return;
      document.body.appendChild(panel(data.creator));
    } catch (e) {
      // Dashboard not running — stay silent.
    }
  }

  let lastUrl = location.href;
  setInterval(() => {
    if (location.href !== lastUrl) { lastUrl = location.href; inject(); }
  }, 1500);
  inject();
})();
