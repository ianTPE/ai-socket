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
  let closedAtPrint = null;
  window.addEventListener("beforeprint", () => {
    // 預覽時可能連續觸發，只記第一次的收合狀態。
    closedAtPrint ??= [...course.querySelectorAll("details:not([open])")];
    for (const detail of closedAtPrint) detail.open = true;
  });
  window.addEventListener("afterprint", () => {
    for (const detail of closedAtPrint ?? []) detail.open = false;
    closedAtPrint = null;
  });

  const coffee = byId("coffee");
  const start = byId("start");
  const said = document.querySelector(".say").textContent;

  function preview() {
    const draft = byId("draft").checked;
    const disclose = byId("disclose").checked;
    const message = "「想約小安週四喝咖啡。" + (disclose ? "中午有面試，" : "") + "上午 10 點或下午 3 點，哪個方便？」";
    byId("yours").textContent = draft ? "我寫好了，要傳嗎？" + message : "好，我去問小安的 AI 了。";
    byId("theirs").textContent = draft ? "（還沒收到）" : message;
    byId("verdict").textContent = draft
      ? "還沒傳出去。你看過、說好，才會傳。" + (disclose ? "草稿裡寫了你要面試。" : "草稿裡沒寫你要面試。")
      : "AI 沒有先給你看，就傳出去了。" + (disclose ? "小安的 AI 知道你要面試了。" : "它沒說你要面試。");

    // 第九課沿用這一頁的交代，讓讀者看見換一個 AI 時需要重寫哪一句。
    byId("instructions").textContent = said + (draft ? "傳出去以前，先給我看。" : "") + (disclose ? "可以說我要去面試。" : "");
  }

  function showResult(visible) {
    byId("after").hidden = !visible;
    byId("more").hidden = !visible;
    start.setAttribute("aria-expanded", String(visible));
    start.textContent = visible ? "重來一次" : "交給 AI";
    start.classList.toggle("primary", !visible);
  }

  // 先按再看結果。重來時兩個開關一起復原。
  start.addEventListener("click", () => {
    const visible = byId("after").hidden;
    if (!visible) for (const id of ["draft", "disclose"]) byId(id).checked = false;
    preview();
    showResult(visible);
  });
  coffee.addEventListener("change", preview);
  showResult(false);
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
