"use strict";

// The fourteen cases used to be on the home page. They now live in questions.html,
// so old bookmarks such as index.html#case-11 are sent to the same case there.
(() => {
  // Anchors in questions.html, in case order from 01 to 14.
  const CASES = [
    "hotel", "coffee", "folding-keyboard", "lunchboxes", "airport-detour",
    "handoff", "stolen-key", "platform-rules", "offline-desk", "public-order",
    "insolvency-takeover", "guardianship", "death-succession", "dual-trust",
  ];
  const MOVED = { "#case-picker": "case-list", "#records": "hotel" };
  CASES.forEach((anchor, index) => {
    MOVED[`#case-${String(index + 1).padStart(2, "0")}`] = anchor;
  });

  function redirect() {
    const anchor = MOVED[location.hash];
    if (anchor) location.replace("./questions.html#" + anchor);
  }

  window.addEventListener("hashchange", redirect);
  redirect();
})();
