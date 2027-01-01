[English README](README.md) · [繁體中文網站](https://iantpe.github.io/ai-socket/zh-tw/) · [English website](https://iantpe.github.io/ai-socket/)

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25789427.svg)](https://doi.org/10.5281/zenodo.25789427)

# AI Socket｜從 2060 年往回看今天

[首頁總覽](https://iantpe.github.io/ai-socket/zh-tw/) · [15 個未來案例](https://iantpe.github.io/ai-socket/zh-tw/questions.html) · [18＋1 道防範邊界](https://iantpe.github.io/ai-socket/zh-tw/framework.html) · [22 篇思考隨筆](https://iantpe.github.io/ai-socket/zh-tw/essays.html) · [驗算附錄](https://iantpe.github.io/ai-socket/zh-tw/spec.html)

## 為什麼是 2060 年？

1926 年，美國[近六成住宅通了電](https://www2.census.gov/library/publications/1975/compendia/hist_stats_colonial-1970/hist_stats_colonial-1970p2-chS.pdf#page=17)，不同廠牌的插頭已大致通用。從 Harvey Hubbell 在 1904 年取得可分離式插頭專利，到 1931 年牆上插座普及，這段[插頭與插座的發展史](https://www.sparkmuseum.org/the-story-of-the-invention-of-the-electrical-plug/)跨了約 27 年。

**如果也給 AI 三十年呢？** AI Socket 是 Ian Chou 的獨立研究，**並不是要研發一套待商用的軟體系統**。[首頁](zh-tw/index.html)借用這段歷史的時間尺度，想像到了 2060 年，請 AI 替你辦事就像用電一樣平常，再回頭看 2026 年有哪些共同規則與制度邊界值得現在就談。AI 可能走得更快、更慢，或走向不同的未來。

## 為什麼叫 AI Socket？

換個廠牌的電風扇，家裡原有的插座還能用。換一家 AI 公司呢？假設新竹一家五人公司替你管理 AI，另一家機構保管你的行事曆與收據。小公司歇業後，你能否只換 AI，讓新代理人接著追一筆還沒退完的款項？

每個「插座」代表一道責任邊界。研究會追問誰有權替你辦事、誰能保管和閱讀紀錄、哪些事實可以查驗，以及哪些爭議仍須由契約、監理與法院處理。

## 從假想的 2060 年，回頭問今天的五個問題

1. **點頭與事前篩選** — Passkey 與數位簽章能證明「動作出自哪個帳號」，卻不能證明本人親自看過最終條件。今天的慣例很少區分「本人點頭」與「AI 照長期規則代答」（[案例 02：咖啡邀約](zh-tw/questions.html#coffee)），也查不到進入比較前 AI 先悄悄濾掉了哪些選項（[邊界 ⑮](zh-tw/framework.html#socket-15)）。
2. **協商與社交模糊** — 跨代理通訊協定能交換任務狀態，但人類不會為了約半小時而攤開家人的回診紀錄，也不願被迫在協定裡標明「我是真沒空，還是不想見你」（[第一句私話](zh-tw/questions.html#first)）；臨時改心意與外部訂位之間的時間差，也需要明確的緊急斷路（[邊界 ⑧](zh-tw/framework.html#socket-08)）。
3. **辦事與保管分家** — 使用者能否自管資料或另選保管人？授權保管時，能否保留閱讀權？復原舊備份後，怎麼確保已撤回的舊權限不會跟著恢復（[邊界 ⑭](zh-tw/framework.html#portability)）？
4. **半途交接與雙邊對帳** — 想像你的 AI 回報 San Jose 出差訂房在入住前 72 小時可全額退費，兩週前取消時飯店 AI 卻拒絕退款（[案例 01：訂房退費](zh-tw/questions.html#hotel)），或是退款退到一半原本的 AI 公司歇業了（[案例 06：換商追款](zh-tw/questions.html#handoff)）。如果沒有任何一家平台同時握有兩邊紀錄，單方對話截圖就對不出真相，雙方須各自留存可局部揭露的收據（[邊界 ⑥](zh-tw/framework.html#socket-06)）；換新 AI 接手未結款項時也需要對稱的狀態核對，才不會重複扣款或漏追差額（[邊界 ⑫](zh-tw/framework.html#socket-12)）。
5. **人與組織的生老病死** — 在數十年間，人會失智、身故或由家人共管，公司會破產、合併或發生雙信託利益衝突（[案例 11–14](zh-tw/questions.html#insolvency-takeover)）。制度需要治理權接續機制來擋下失效舊憑證、移交帳務並預設封存私人記憶（[邊界 ⑰ 與 ⑱](zh-tw/framework.html#sockets)），同時保留不用 AI 時的人工管道（[邊界 ⑨](zh-tw/framework.html#socket-09)）。

## 網站閱讀結構

- **[首頁總覽（`zh-tw/index.html`）](zh-tw/index.html)** — 從插頭通用的歷史談起，並排比較假想的 2060 年和 2026 年的做法。
- **[15 個「2026 第一代 AI vs. 2060」案例（`zh-tw/questions.html`）](zh-tw/questions.html#cases)** — 依「訂單與付款」「日常幫忙」「誰訂規則」「誰能作主」分成四組共十五個日常與組織情境（訂房退費、咖啡邀約、折疊鍵盤、五個便當、機場改道、換商追款、盜刷止血、排序驟降、手機摔壞、停業命令、破產接管、失智監護、身故繼承、雙信託交易、會議室）。每案並排比較「2026 年用 Muse、ChatGPT dot、Grok Bot 這一代小幫手是什麼情況」與「假如 2060 年 AI 像電力一樣普及，哪些做法還管用」，再點出三個往回看的方向；另收錄[收據保管與時間存證](zh-tw/questions.html#custody)、私密資訊、衍生記憶與社交模糊討論。
- **[18＋1 道防範邊界（`zh-tw/framework.html`）](zh-tw/framework.html#sockets)** — 自然人與法人共用的對稱角色定義、五個治理作用域、18 道防範邊界與跨層標準治理原則（＋1）、六項爭端取捨、四種授權維度與 48 個邊界檢查項。
- **[22 篇思考隨筆（`zh-tw/essays.html`）](zh-tw/essays.html#contents)** — 分三輯保留這份研究如何從「兩個私人 AI 替主人喬出半小時」出發，一步步追問到記憶、推論與決定權邊界的思考過程。

## 驗算附錄：邏輯自洽草稿

三份驗算草稿與一個排序算例記錄了這份研究如何測試假設。Python 與 JavaScript 兩套程式結果一致，只表示它們對這些輸入得出了相同的判讀。這些結果無法證明未來會怎麼發展，也不構成法律意見。

- **[v0.1 核准證據驗算](zh-tw/spec.html)**（[英文主版](spec/ai-socket-evidence-verification-v0.1.md) · [繁體中文版](spec/ai-socket-evidence-verification-v0.1.zh-TW.md)，第 8 節附 2026-12-25 Muse 雙帳號單次實測紀要）— 分開檢驗登記憑證答覆與獨立確認流程佐證，標出超出當時證據的轉述；附 [19 組基礎案例](spec/test-vectors-v0.1.json)與 [209 組正向／51 組錯誤輸入的擴充集](spec/test-vectors-v0.1-extended.json)。
- **[v0.2 治理與接續驗算](zh-tw/spec-v02.html)**（[英文主版](spec/ai-socket-governance-and-succession-v0.2.md) · [繁體中文版](spec/ai-socket-governance-and-succession-v0.2.zh-TW.md) · [47 案架構壓力測試](docs/architecture-stress-test.zh-TW.md) · [覆蓋與減法診斷](docs/test-vector-subtraction-analysis.zh-TW.md)）— 驗算破產、監護、身故、合併、更換受託人、多人連署與利益衝突迴避（對應邊界 ⑰ 與 ⑱）；附 [125 組正向／76 組錯誤輸入](spec/test-vectors-v0.2.json)與 [1,081 組正向／214 組錯誤輸入的擴充集](spec/test-vectors-v0.2-extended.json)。
- **[v0.3 保管與遷移驗算](zh-tw/spec-v03.html)**（[英文主版](spec/ai-socket-data-custody-and-portability-v0.3.md) · [繁體中文版](spec/ai-socket-data-custody-and-portability-v0.3.zh-TW.md)）— 驗算保管、閱讀、使用與出示四權分離、備份復原不復活已撤權限、復原版本比對與共同控制揭露；附 [53 組正向／30 組錯誤輸入](spec/test-vectors-v0.3.json)。
- **[排序算例（`zh-tw/lab.html`）](zh-tw/lab.html#ranking)** — 以四堂攝影課窮舉 81 組評分組合，離線說明候選篩選與推論採用權切換的差異。
- **`docs/` 早期推導工作筆記** — 收錄 2026 年 12 月推導過程中撰寫的三份專題研究稿與離線實驗碼：三十年尺度下的保管人更換（[`docs/portability-2056.zh-TW.md`](docs/portability-2056.zh-TW.md)）、跨代理人未結退款接續（[`docs/agent-continuity-v0.4.zh-TW.md`](docs/agent-continuity-v0.4.zh-TW.md)）與人們願意持續開啟的煞車限制（[`docs/limits-that-stay-on.zh-TW.md`](docs/limits-that-stay-on.zh-TW.md)）。

可用 Python 3 或 Node.js 離線執行附錄驗算程式：

```sh
python3 -B spec/verify.py && python3 -B spec/verify.py spec/test-vectors-v0.1-extended.json
python3 -B spec/verify_v02.py && python3 -B spec/verify_v02.py spec/test-vectors-v0.2-extended.json
python3 -B spec/verify_v03.py
node spec/verify.mjs && node spec/verify_v02.mjs && node spec/verify_v03.mjs
```

## 本機預覽

可直接用瀏覽器開啟 `zh-tw/index.html` 或 `index.html`；若要模擬 GitHub Pages 子路徑，請在專案根目錄執行（僅需 Python 3 標準函式庫）：

```sh
python3 tools/preview.py
```

開啟[繁中首頁](http://127.0.0.1:8000/ai-socket/zh-tw/)或[英文首頁](http://127.0.0.1:8000/ai-socket/)，按 `Ctrl+C` 停止；若連接埠忙碌可加上 `--port 8080`。預覽伺服器只監聽本機，僅提供白名單內的靜態檔案。

| 檔案 | 用途 |
| --- | --- |
| `index.html` | 插座普及的歷史、2060 對照 2026 的五個問題、插座邊界比喻與閱讀入口 |
| `questions.html` | 四組共十五個「2026 第一代 AI（Muse / dot / Grok Bot）vs. 2060」並排對照案例與三個制度方向，另含收據保管、時間存證、私密資訊與社交模糊討論 |
| `framework.html` | 自然人與法人對稱角色定義、五個治理作用域、18＋1 道防範邊界、六項取捨、四種授權維度與 48 個檢查項 |
| `essays.html` | 三輯共 22 篇思考隨筆導讀（`#essay-01` 至 `#essay-22`） |
| `spec.html`、`spec-v02.html`、`spec-v03.html` | 頁尾驗算附錄：v0.1 核准證據（11 節）、v0.2 治理與接續（12 節）、v0.3 保管與遷移（9 節） |
| `lab.html`、`assets/lab.js` | 頁尾排序算例：清單篩選、推論採用權切換與 81 組評分組合窮舉 |
| `assets/cases.js` | 將首頁舊案例書籤（`index.html#case-01` 至 `#case-14`、`#case-picker`、`#records`）轉向 `questions.html` |
| `zh-tw/` | 上述八個 HTML 頁面的繁體中文版，共用根目錄 `assets/` |
| `assets/site.css`、`assets/mark.svg`、`assets/hero.webp` | 全站響應式與列印樣式、站台識別與首頁插圖 |

中英文網站皆使用相對路徑與本機資產，無建置步驟、外部套件或追蹤器；關閉 JavaScript 仍可完整閱讀各頁內容。

## 全站驗證

```sh
python3 -B tools/check.py
```

此離線檢查會在記憶體中測試預覽伺服器與中英文共 16 個頁面，核對四項主選單（`NAV_PAGES`）、雙向語言切換、站內連結與錨點、18＋1 邊界索引及正式名稱一致性、四組十五案結構與舊書籤轉址，逐字比對三份驗算附錄網頁與 Markdown 原稿，獨立枚舉排序算例，並以 `spec/verify.py`、`spec/verify_v02.py`、`spec/verify_v03.py` 跑完五份測試向量（共 1,487 組正向案例與 371 組錯誤輸入）。外部連結僅檢查 HTTPS 與允許網域，不發送網路請求。

## GitHub Pages 發布方式

專案為 `ianTPE/ai-socket`：`main` 保存原始碼、研究紀錄與檢查工具，`gh-pages` 僅放公開靜態網站。

1. 先在 `main` 通過驗證並提交變更；將根目錄八個英文 HTML、`zh-tw/` 下八個繁中 HTML、`assets/` 與 `.nojekyll` 同步至 `gh-pages` 根目錄，確認差異後推送。
2. 在 GitHub 專案的 **Settings -> Pages -> Deploy from a branch** 選擇 `gh-pages` 與 `/ (root)`。
3. 部署後開啟雙語首頁，抽測語言切換、圖片與 `questions.html#dual-trust`、`framework.html#adoption`、`essays.html#essay-22`、`lab.html#ranking`、`spec.html#section-11`、`spec-v02.html#section-12`、`spec-v03.html#section-9` 等既有錨點，確保舊連結持續有效。

## 獨立研究聲明與授權條款

**獨立個人研究聲明**：AI Socket 為作者 Ian Chou（`ianTPE`）於 2026 年 12 月獨立構思與完成之個人研究，未受任何雇主、客戶或機構資助或指示，亦不代表任何現任或未來任職機構之立場或資產。

**永久封存紀錄（`v2026.12`）**：[DOI: 10.5281/zenodo.25789427](https://doi.org/10.5281/zenodo.25789427)（於 2026 年 12 月 30 日封存於 Zenodo）。

Copyright (c) 2026 Ian Chou (ianTPE). AI Socket Original Research. 本專案依 [CC BY-NC-ND 4.0](LICENSE)（姓名標示—非商業性—禁止改作 4.0 國際）公開供閱讀與引用；商業使用與改作權利均由作者保留。
