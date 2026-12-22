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
    const reason = byId("disclose").checked ? "我中午有面試。" : "";
    const when = byId("infer").checked ? "上午 10 點方便嗎？" : "上午 10 點或下午 3 點，你哪個時間方便？";
    byId("audience").textContent = send ? "小安會收到這則訊息" : "只有你看得到的草稿";
    byId("message").textContent = "小安，週四想約你喝杯咖啡，大概半小時。" + reason + when;
    byId("memory").textContent = byId("remember").checked
      ? "兩個空檔都會另存七天，不含面試的事。"
      : "用完就不另存這兩個空檔。";
  }

  function showConcepts(visible) {
    coffee.classList.toggle("revealed", visible);
    concepts.hidden = !visible;
    reveal.setAttribute("aria-expanded", String(visible));
    reveal.textContent = visible ? "收起授權名稱" : "揭曉四種授權";
  }

  coffee.addEventListener("change", preview);
  reveal.addEventListener("click", () => showConcepts(concepts.hidden));
  byId("reset").addEventListener("click", () => {
    for (const item of choices) item.checked = false;
    showConcepts(false);
    preview();
    choices[0].focus();
  });
  preview();
  window.addEventListener("pageshow", preview);
  coffee.hidden = false;
})();
