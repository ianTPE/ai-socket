(() => {
  "use strict";

  const byId = id => document.getElementById(id);
  const course = document.querySelector(".lessons");
  const lessons = [...course.querySelectorAll(".lesson")];
  const steps = [...document.querySelectorAll(".course-steps a")];

  function showLesson(moveFocus) {
    const lesson = lessons.find(item => "#" + item.id === location.hash) || lessons[0];
    for (const item of lessons) item.classList.toggle("current", item === lesson);
    for (const link of steps) {
      if (link.hash === "#" + lesson.id) link.setAttribute("aria-current", "step");
      else link.removeAttribute("aria-current");
    }
    course.classList.add("teaching");
    const heading = lesson.querySelector("h2");
    document.title = heading.textContent + "｜AI 插座入門";
    if (moveFocus) heading.focus({preventScroll: true});
    window.scrollTo(0, 0);
  }

  showLesson(false);
  window.addEventListener("hashchange", () => {
    if (!location.hash || location.hash.startsWith("#lesson-")) showLesson(true);
  });

  // 同一頁保留每堂課的展開狀態。列印時展開所有情境，結束後復原。
  let closedAtPrint = [];
  window.addEventListener("beforeprint", () => {
    closedAtPrint = [...course.querySelectorAll("details:not([open])")];
    for (const detail of closedAtPrint) detail.open = true;
  });
  window.addEventListener("afterprint", () => {
    for (const detail of closedAtPrint) detail.open = false;
  });

  const coffee = byId("coffee");
  const choices = [...coffee.querySelectorAll("input")];
  const reveal = byId("reveal");
  const concepts = byId("concepts");

  function preview() {
    const send = byId("send").checked;
    const disclose = byId("disclose").checked;
    const infer = byId("infer").checked;
    const when = infer ? "上午 10 點方便嗎？" : "上午 10 點或下午 3 點，哪個時間方便？";
    byId("audience").textContent = send ? "小安的 AI 會收到" : "草稿，只有你看得到";
    byId("message").textContent = "週四想約小安喝杯咖啡，半小時就好。" + (disclose ? "我中午要面試。" : "") + when;
    byId("memory").textContent = byId("remember").checked
      ? "兩個空檔都會另存七天，方便改約。"
      : "用完就不另存這兩個空檔。";

    // 第九課沿用這一頁的預演，讓讀者看見改用電子郵件時需要重寫的交代。
    byId("instructions").textContent = [
      "週四幫我約小安喝咖啡，半小時就好。",
      send ? "可以直接問小安的 AI。" : "草稿先給我看，等我同意才傳給小安的 AI。",
      infer ? "照往例只提上午 10 點，" : "上午 10 點、下午 3 點都列出來，",
      disclose ? "可以提到我中午要面試。" : "別說我去面試。",
      byId("remember").checked ? "兩個空檔都另存七天，方便改約。" : "用完不另存空檔。"
    ].join("");
  }

  function showConcepts(visible) {
    coffee.classList.toggle("revealed", visible);
    concepts.hidden = !visible;
    reveal.setAttribute("aria-expanded", String(visible));
    reveal.textContent = visible ? "收起並保留選擇" : "再試另外三個選擇";
  }

  coffee.addEventListener("change", preview);
  reveal.addEventListener("click", () => showConcepts(concepts.hidden));
  byId("reset").addEventListener("click", () => {
    for (const item of choices) item.checked = false;
    showConcepts(false);
    preview();
    choices[0].focus();
  });
  const slots = byId("slots");
  function compareSlots() {
    const mode = slots.querySelector("input:checked").value;
    byId("preference").textContent = mode === "skip" ? "這次沒有推測偏好。" : "你可能比較喜歡上午。";
    byId("offered").textContent = mode === "filter" ? "上午 10 點" : "上午 10 點、下午 3 點";
    byId("match").textContent = mode === "filter"
      ? "小安選不到時間。你們都有空的下午被刪掉了。"
      : "小安可以選下午 3 點。";
  }

  slots.addEventListener("change", compareSlots);
  function refreshPreviews() {
    preview();
    compareSlots();
  }
  refreshPreviews();
  window.addEventListener("pageshow", refreshPreviews);
  coffee.hidden = false;
  slots.hidden = false;
})();
