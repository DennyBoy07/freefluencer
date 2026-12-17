# Freefluencer Chrome extension

Load unpacked in Chrome: `chrome://extensions` → Developer mode → Load
unpacked → select this `extension/` folder.

- **Popup** — search creators from any page via the local dashboard API.
- **Profile panel** — on Instagram, TikTok, YouTube and X profile pages,
  a panel shows the creator's Freefluencer stats (followers, engagement,
  niche, public email) when the creator is in your local index.

Needs the local dashboard running: `python -m freefluencer web`
(http://127.0.0.1:8765). Nothing leaves your machine — the extension only
talks to localhost. Creators not in your local index show nothing; grow the
index with `freefluencer seed --pack real` or `freefluencer index import`.
