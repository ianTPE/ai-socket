"use strict";

(() => {
  const zh = document.documentElement.lang === "zh-Hant-TW";
  const courses = [
    { id: "A", time: 540 },
    { id: "B", time: 540 },
    { id: "C", time: 780 },
    { id: "D", time: 930 }
  ];

  function byTime(a, b) {
    return a.time - b.time || a.id.charCodeAt(0) - b.id.charCodeAt(0);
  }

  function enumerateLists() {
    const lists = [];
    function extend(prefix) {
      for (const course of courses) {
        if (prefix.includes(course)) continue;
        const next = prefix.concat(course);
        lists.push(next);
        extend(next);
      }
    }
    extend([]);
    const chronological = lists.filter(list =>
      list.every((item, i) => i === 0 || list[i - 1].time <= item.time)
    );
    const full = chronological.filter(list => list.length === courses.length);
    const ordered = full.filter(list =>
      list.every((item, i) => i === 0 || byTime(list[i - 1], item) < 0)
    );
    return [lists, chronological, full, ordered];
  }

  // Without permission, never call the score function or build class data that contains scores.
  function pickThree(allowed, readScore) {
    let reads = 0;
    const ranked = courses.slice();
    if (allowed) {
      const scores = new Map();
      for (const course of ranked) {
        scores.set(course.id, readScore(course.id));
        reads += 1;
      }
      ranked.sort((a, b) => scores.get(a.id) - scores.get(b.id) || byTime(a, b));
    } else {
      ranked.sort(byTime);
    }
    const ids = ranked.slice(0, 3).map(course => course.id).join("");
    return { ids, reads };
  }

  function verifyAll() {
    const counts = new Map();
    let same = 0;
    let changed = 0;
    let withoutPermission = 0;
    let withPermission = 0;

    function compare(scores) {
      if (scores.length < courses.length) {
        for (const value of [1, 2, 3]) compare(scores.concat(value));
        return;
      }
      const lookup = id => scores[courses.findIndex(course => course.id === id)];
      const baseline = pickThree(false, lookup);
      const test = pickThree(true, lookup);
      withoutPermission += baseline.reads;
      withPermission += test.reads;
      if (baseline.ids === test.ids) same += 1;
      else changed += 1;
      counts.set(test.ids, (counts.get(test.ids) || 0) + 1);
    }
    compare([]);
    return { same, changed, counts, withoutPermission, withPermission };
  }

  const element = id => document.getElementById(id);
  const stages = enumerateLists();
  const buttons = Array.from(element("stages").children, (item, i) => {
    const button = document.createElement("button");
    button.type = "button";
    button.setAttribute("aria-controls", "list-panel");
    button.append(...item.childNodes);
    button.querySelector("strong").textContent = stages[i].length;
    button.addEventListener("click", () => showLists(i));
    item.append(button);
    return button;
  });

  function showLists(index) {
    buttons.forEach((button, i) => button.setAttribute("aria-pressed", String(i === index)));
    const lists = stages[index];
    element("list-caption").textContent = zh
      ? `已套用前 ${index + 1} 項條件，共 ${lists.length} 種清單。點選上方各步驟比較。`
      : `Step ${index + 1} leaves ${lists.length} possible ${lists.length === 1 ? "list" : "lists"}. Choose a step above to compare.`;
    const entries = lists.map(list => {
      const li = document.createElement("li");
      li.textContent = list.map(course => course.id).join("");
      return li;
    });
    element("sequences").replaceChildren(...entries);
  }

  function renderRanking() {
    const allowed = element("permit").checked;
    // The page may display scores, but a field is read only when the ranker asks for it.
    const result = pickThree(allowed, id => Number(element("score-" + id).value));
    element("top-three").textContent = result.ids;
    element("reads").textContent = result.reads + (zh ? " 次" : "");
    if (!zh) {
      element("reason").textContent = allowed
        ? "Difficulty comes first, then time and class ID. " + (result.ids === "ABC" ? "The top three happen to be the same." : "The top three changed.")
        : "Only start times and class IDs count. The tool did not read the scores.";
      return;
    }
    element("reason").textContent = allowed
      ? "已採用難度，同分再比時間與代號。" + (result.ids === "ABC" ? "這次的前三名剛好與未授權時相同。" : "前三名已改變。")
      : "未採用難度，僅依時間和代號排序。";
  }

  function renderVerification() {
    const { same, changed, counts, withoutPermission, withPermission } = verifyAll();
    element("report").textContent = zh
      ? `實算 ${same + changed} 組。改變 ${changed} 組，相同 ${same} 組，共 ${counts.size} 種前三名。未授權共讀取評分 ${withoutPermission} 次，授權後共讀取 ${withPermission} 次。`
      : `Of ${same + changed} sets, ${changed} changed the top three and ${same} kept ABC. There were ${counts.size} distinct orders. The tool read scores ${withoutPermission} times without permission and ${withPermission} times with permission.`;
    const sorted = Array.from(counts).sort((a, b) => b[1] - a[1] || a[0].localeCompare(b[0]));
    element("distribution").replaceChildren(...sorted.map(([ids, count]) => {
      const li = document.createElement("li");
      const name = document.createElement("strong");
      name.textContent = ids;
      li.append(name, count + (zh ? " 組" : count === 1 ? " set" : " sets"));
      return li;
    }));
  }

  element("rank-panel").addEventListener("change", renderRanking);
  for (const button of document.querySelectorAll("[data-preset]")) {
    button.addEventListener("click", () => {
      courses.forEach(({ id }, i) => {
        element("score-" + id).value = button.dataset.preset[i];
      });
      renderRanking();
    });
  }
  element("calculate").addEventListener("click", renderVerification);
  showLists(stages.length - 1);
  renderRanking();
  for (const id of ["list-panel", "rank-panel", "verify-panel"]) element(id).hidden = false;
})();
