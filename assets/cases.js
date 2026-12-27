"use strict";

(() => {
  const picker = document.getElementById("case-picker");
  const archive = document.getElementById("case-archive");
  if (!picker || !archive) return;

  const zh = document.documentElement.lang === "zh-Hant-TW";
  const element = id => document.getElementById(id);
  const pills = Array.from(picker.querySelectorAll(".case-pill"));
  const total = pills.length;
  // Buttons are grouped by situation, so page order differs from case numbers. Always match cases by href.
  const pillFor = id => pills.find(pill => pill.getAttribute("href") === "#" + id);
  const langSwitch = document.querySelector(".lang-switch");
  const baseLangHref = langSwitch ? langSwitch.getAttribute("href").split("#")[0] : "";

  const caseStatus = element("case-status");
  const heroEyebrow = element("hero-eyebrow");
  const headline = element("headline");
  const heroStory = element("hero-story");
  const recordsBtn = element("records-btn");
  const nextHero = element("next-hero");
  const nextHeroLabel = element("next-hero-label");
  const recordsSection = element("records");
  const recordsEyebrow = element("records-eyebrow");
  const checkTitle = element("check-title");
  const recordPair = element("record-pair");
  const recordFinding = element("record-finding");
  const recordSockets = element("record-sockets");
  const recordNext = element("record-next");
  const nextRecords = element("next-records");
  const nextRecordsLabel = element("next-records-label");

  headline.setAttribute("tabindex", "-1");
  picker.setAttribute("tabindex", "-1");

  const cleanText = node => node.textContent.replace(/\s+/g, " ").trim();
  const drawers = Array.from(archive.querySelectorAll(".case-drawer"));
  const cases = [
    {
      id: "case-01",
      num: "01",
      tag: pillFor("case-01").dataset.tag || "",
      heroEyebrow: heroEyebrow.textContent,
      headline: headline.innerHTML,
      headlineText: cleanText(headline),
      story: heroStory.innerHTML,
      recordsEyebrow: recordsEyebrow.textContent,
      checkTitle: checkTitle.textContent,
      pair: recordPair.innerHTML,
      finding: recordFinding.innerHTML,
      sockets: recordSockets.innerHTML,
      next: recordNext.innerHTML
    },
    ...drawers.map(drawer => {
      const body = drawer.querySelector(".drawer-body");
      const num = cleanText(drawer.querySelector(".num"));
      const tag = cleanText(drawer.querySelector(".drawer-tag"));
      const headlineNode = drawer.querySelector(".drawer-headline");
      return {
        id: body.id,
        num,
        tag,
        heroEyebrow: zh
          ? `AI 插座　／　假想案例 ${num}／${total}・${tag}`
          : `AI Socket / Case ${num} of ${total} · ${tag}`,
        headline: headlineNode.innerHTML,
        headlineText: cleanText(headlineNode),
        story: drawer.querySelector(".drawer-story").innerHTML,
        recordsEyebrow: drawer.querySelector(".drawer-eyebrow").textContent,
        checkTitle: drawer.querySelector(".drawer-title").textContent,
        pair: drawer.querySelector(".drawer-pair").innerHTML
          .replace(/<h5\b/g, "<h3")
          .replace(/<\/h5>/g, "</h3>"),
        finding: drawer.querySelector(".drawer-finding").innerHTML,
        sockets: drawer.querySelector(".drawer-sockets").innerHTML,
        next: drawer.querySelector(".drawer-next").innerHTML
      };
    })
  ];

  function isPlainLeftClick(event) {
    return event.button === 0 && !event.metaKey && !event.ctrlKey && !event.shiftKey && !event.altKey;
  }

  function scrollBehavior() {
    return window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches
      ? "auto"
      : "smooth";
  }

  function indexFromHash(hash) {
    if (!hash) return -1;
    const id = hash.slice(1);
    return cases.findIndex(item => item.id === id);
  }

  let current = 0;

  function selectCase(index, options = {}) {
    const { historyMode = "none", announce = false, focusHeadline = false } = options;
    current = (index + cases.length) % cases.length;
    const item = cases[current];
    const following = cases[(current + 1) % cases.length];

    heroEyebrow.textContent = item.heroEyebrow;
    headline.innerHTML = item.headline;
    heroStory.innerHTML = item.story;
    recordsEyebrow.textContent = item.recordsEyebrow;
    checkTitle.textContent = item.checkTitle;
    recordPair.innerHTML = item.pair;
    recordFinding.innerHTML = item.finding;
    recordSockets.innerHTML = item.sockets;
    recordNext.innerHTML = item.next;

    const nextText = zh
      ? `下一個案例：${following.num} ${following.tag}`
      : `Next case: ${following.num} ${following.tag}`;
    nextHeroLabel.textContent = nextText;
    nextRecordsLabel.textContent = nextText;
    nextHero.setAttribute("href", "#" + following.id);
    nextRecords.setAttribute("href", "#" + following.id);

    const selected = pillFor(item.id);
    pills.forEach(pill => {
      if (pill === selected) pill.setAttribute("aria-current", "true");
      else pill.removeAttribute("aria-current");
    });

    const targetHash = "#" + item.id;
    if (historyMode === "push" && history.pushState && location.hash !== targetHash) {
      history.pushState({ caseId: item.id }, "", targetHash);
    } else if (historyMode === "replace" && history.replaceState && location.hash !== targetHash) {
      history.replaceState({ caseId: item.id }, "", targetHash);
    }

    if (langSwitch) {
      const keepClean = current === 0 && !location.hash.startsWith("#case-");
      langSwitch.setAttribute("href", keepClean ? baseLangHref : baseLangHref + targetHash);
    }

    if (announce && caseStatus) {
      caseStatus.textContent = zh
        ? `已切換至案例 ${item.num}（共 ${total} 案）：${item.tag}。${item.headlineText}`
        : `Showing case ${item.num} of ${total}: ${item.tag}. ${item.headlineText}`;
    }

    if (focusHeadline) {
      headline.focus({ preventScroll: true });
    }
  }

  pills.forEach((pill, position) => {
    const index = indexFromHash(pill.getAttribute("href"));
    pill.addEventListener("click", event => {
      if (!isPlainLeftClick(event)) return;
      event.preventDefault();
      const mode = index === current ? "replace" : "push";
      selectCase(index, { historyMode: mode, announce: true });
    });
    pill.addEventListener("keydown", event => {
      if (event.key !== "ArrowRight" && event.key !== "ArrowLeft") return;
      event.preventDefault();
      const step = event.key === "ArrowRight" ? 1 : -1;
      // Arrow keys follow the on-screen order. The next-case button follows the case numbers.
      const target = pills[(position + step + total) % total];
      target.focus();
      selectCase(indexFromHash(target.getAttribute("href")), { historyMode: "replace", announce: true });
    });
  });

  nextHero.addEventListener("click", event => {
    if (!isPlainLeftClick(event)) return;
    event.preventDefault();
    selectCase(current + 1, { historyMode: "push", announce: true });
  });

  nextRecords.addEventListener("click", event => {
    if (!isPlainLeftClick(event)) return;
    event.preventDefault();
    selectCase(current + 1, { historyMode: "push", announce: true, focusHeadline: true });
    picker.scrollIntoView({ behavior: scrollBehavior(), block: "start" });
  });

  if (recordsBtn && recordsSection) {
    recordsBtn.addEventListener("click", event => {
      if (!isPlainLeftClick(event)) return;
      event.preventDefault();
      recordsSection.scrollIntoView({ behavior: scrollBehavior(), block: "start" });
      recordsSection.focus({ preventScroll: true });
    });
  }

  for (const topLink of document.querySelectorAll('a[href="#top"]')) {
    topLink.addEventListener("click", event => {
      if (!isPlainLeftClick(event)) return;
      event.preventDefault();
      window.scrollTo({ top: 0, behavior: scrollBehavior() });
      picker.focus({ preventScroll: true });
    });
  }

  function syncFromLocation() {
    const target = indexFromHash(location.hash);
    if (target >= 0) {
      if (target !== current) selectCase(target, { historyMode: "none", announce: true });
      return;
    }
    if (current !== 0) selectCase(0, { historyMode: "none", announce: true });
    else if (langSwitch) langSwitch.setAttribute("href", baseLangHref);
  }

  window.addEventListener("popstate", syncFromLocation);
  window.addEventListener("hashchange", syncFromLocation);

  const initial = indexFromHash(location.hash);
  archive.hidden = true;
  selectCase(initial >= 0 ? initial : 0, { historyMode: "none", announce: false });
  if (initial > 0) {
    picker.scrollIntoView({ behavior: "auto", block: "start" });
    headline.focus({ preventScroll: true });
  }
})();
