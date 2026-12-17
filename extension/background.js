// Freefluencer background service worker (MV3). Keeps the extension alive
// and opens the dashboard on install.
chrome.runtime.onInstalled.addListener(() => {
  console.log("Freefluencer installed — start the dashboard with `python -m freefluencer web`.");
});
