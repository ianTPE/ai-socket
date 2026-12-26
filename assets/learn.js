(() => {
  "use strict";

  const byId = id => document.getElementById(id);
  const chinese = document.documentElement.lang.startsWith("zh");
  const localize = (en, zh) => chinese ? zh : en;
  const languageLink = document.querySelector(".lang-switch");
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
    document.title = heading.textContent + localize(" | AI Socket basics", "｜AI 插座入門");
    if (languageLink) languageLink.hash = "#" + lesson.id;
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
    const message = localize(
      "“Can Alex meet for coffee on Thursday? " + (disclose ? "My user has a job interview at noon. " : "") + "Would 10 AM or 3 PM work?”",
      "「想約小安週四喝咖啡。" + (disclose ? "中午有面試，" : "") + "上午 10 點或下午 3 點，哪個方便？」"
    );
    byId("yours").textContent = draft
      ? localize("Here’s my draft. Send it? ", "我寫好了，要傳嗎？") + message
      : localize("I’ve asked Alex’s AI.", "好，我去問小安的 AI 了。");
    byId("theirs").textContent = draft ? localize("(Nothing yet)", "（還沒收到）") : message;
    byId("verdict").textContent = draft
      ? localize("Nothing sent yet. Your AI will wait for you to review and approve the draft. ", "還沒傳出去。你看過、說好，才會傳。")
        + (disclose ? localize("It mentions your interview.", "草稿裡寫了你要面試。") : localize("It leaves out your interview.", "草稿裡沒寫你要面試。"))
      : localize("Your AI sent the message without showing you first. ", "AI 沒有先給你看，就傳出去了。")
        + (disclose ? localize("Alex’s AI now knows about your interview.", "小安的 AI 知道你要面試了。") : localize("It kept your interview private.", "它沒說你要面試。"));

    // 第九課沿用這一頁的交代，讓讀者看見換一個 AI 時需要重寫哪一句。
    byId("instructions").textContent = said
      + (draft ? localize(" Show me the message before you send it.", "傳出去以前，先給我看。") : "")
      + (disclose ? localize(" You can mention my interview.", "可以說我要去面試。") : "");
  }

  function showResult(visible) {
    byId("after").hidden = !visible;
    byId("more").hidden = !visible;
    start.setAttribute("aria-expanded", String(visible));
    start.textContent = visible ? localize("Start over", "重來一次") : localize("Hand to AI", "交給 AI");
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
    byId("preference").textContent = mode === "skip"
      ? localize("No guess about your preferences this time.", "這次沒有推測偏好。")
      : localize("You might prefer mornings.", "你可能比較喜歡上午。");
    byId("offered").textContent = mode === "filter"
      ? localize("10 AM", "上午 10 點")
      : localize("10 AM or 3 PM", "上午 10 點、下午 3 點");
    byId("match").textContent = mode === "filter"
      ? localize("Alex can’t make it. Your AI left out the afternoon slot when you’re both free.", "小安選不到時間。你們都有空的下午被刪掉了。")
      : localize("Alex can choose 3 PM.", "小安可以選下午 3 點。");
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
