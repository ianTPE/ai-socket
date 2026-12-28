[English README](README.md) · [繁體中文網站](https://iantpe.github.io/ai-socket/zh-tw/) · [English website](https://iantpe.github.io/ai-socket/)

# AI Socket｜AI 插座

[生活案例](https://iantpe.github.io/ai-socket/zh-tw/questions.html) · [研究架構](https://iantpe.github.io/ai-socket/zh-tw/framework.html) · [互動實驗](https://iantpe.github.io/ai-socket/zh-tw/lab.html) · [證據查驗規格 v0.1](https://iantpe.github.io/ai-socket/zh-tw/spec.html) · [治理與接續規格 v0.2](https://iantpe.github.io/ai-socket/zh-tw/spec-v02.html) · [資料自主保管與遷移規格 v0.3](https://iantpe.github.io/ai-socket/zh-tw/spec-v03.html) · [隨筆導讀](https://iantpe.github.io/ai-socket/zh-tw/essays.html)

AI Socket 是 Ian 的獨立研究，探討 AI 代理人之間的共同規則。往後個人和公司都可能有自己的 AI，替自己溝通、訂約、辦事。這項研究要回答：誰有權替本人作主、哪些紀錄應該讓雙方和第三方都能查驗、更換服務商或原公司歇業時怎麼帶走收據，並劃清哪些事能由軟體查驗、哪些事須交給契約和法律。[首頁](zh-tw/index.html)用一頁介紹整個專案。

你應該能分別選擇 AI 小幫手和資料保管人。資料可以自己保管，也可以交給獨立機構。[插座 ⑭](zh-tw/framework.html#portability) 探討如何只換其中一方，保留另一方。

## 飯店當初答應了什麼？

想像你請自己的 AI 聯絡飯店的 AI，訂一間去 San Jose 出差要住的房間。你的 AI 說每晚 280 美元，房費已預付，最晚在入住前 72 小時取消可以全額退款。離入住還有兩週，你請它取消，飯店的 AI 卻說不能退。

你手上有兩個說法，以及一份只有日期和房價的摘要。**你能取回當時的紀錄，交給自己信任的人查證嗎？**

[這個假想案例](zh-tw/questions.html#hotel)是**十五個日常與商業案例**的第一案。全部案例集中在同一頁，依「訂單與付款」「日常幫忙」「誰訂規則」「誰能作主」分成四組（訂房退費、咖啡邀約、折疊鍵盤、五個便當、機場改道、換商追款、盜刷止血、排序驟降、手機摔壞、停業命令、破產接管、失智監護、身故繼承、雙信託交易、會議室），完整涵蓋 18＋1 個插座。雙方的收據可以用來核對各自確認過哪些條件，飯店的訂單則記下系統實際訂了哪種方案。兩者都可能缺漏。只憑 AI 的轉述，無法判斷該不該退款。

假設替你管理個人 AI 的是新竹一家五人公司，你可以另選機構保管收據，也可以找別人查驗。即使原來的公司歇業，仍希望你能只帶走與這筆爭議有關的資料。這是研究目標。

## 從哪裡開始閱讀

- [十五個生活案例與未解問題](zh-tw/questions.html#cases)每個故事只寫一次，後面接三步查證：該向誰要哪些紀錄，哪些事須由契約和制度處理。另有 [Muse 雙帳號單次實測紀要](zh-tw/spec.html#section-8)。
- [18＋1 插座正式定義](zh-tw/framework.html#sockets)說明每個插座的適用範圍，並各附一個案例。⑰「主體變動與治理權接續」與 ⑱「治理資格與集體決議」是待驗證的提案。[整體架構](zh-tw/framework.html#blueprint)定義主體與角色，自然人與法人適用同一套對稱模型，並區分哪些事項可由軟體檢查、哪些須由法律與制度配合。跨層標準治理架構（＋1）涵蓋標準版本、公開測試與查驗成本。
- [攝影課排序實驗](zh-tw/lab.html#ranking)讓你親手改變排序器能用的資料。[三輯 22 篇導讀](zh-tw/essays.html#contents)保留問題的研究脈絡。
- [收據保管與時間存證](zh-tw/questions.html#custody)討論鏈下保管原文、區塊鏈或時間戳記機構提供存證等選項。數位指紋無法還原遺失的收據，存證也無法單獨證明飯店同意過。v0.1 尚未實作這些存證方式。

## AI Socket 證據查驗規格 v0.1

[繁體中文網頁](zh-tw/spec.html) · [英文網頁](spec.html)

[英文主版](spec/ai-socket-evidence-verification-v0.1.md) 與[完整繁體中文版](spec/ai-socket-evidence-verification-v0.1.zh-TW.md) 是從整體架構抽出的第一份可機械查驗規格，分開查驗登記憑證的答覆與獨立確認流程的佐證，並檢查 AI 的回報是否超出當時可取得的證據。執行 `python3 -B spec/verify.py` 即可離線驗算 [19 個測試案例](spec/test-vectors-v0.1.json)、打亂紀錄順序及重複加入紀錄。全站驗證也會執行這套檢查。程式以來源已驗證、格式已整理的資料為前提，無法驗證原始簽章，也無法判斷按下核准的是誰。

[擴充測試集](spec/test-vectors-v0.1-extended.json)另有 209 組正向案例與 51 組錯誤輸入，原本的 V01–V19 維持不變。

```sh
python3 -B spec/verify.py spec/test-vectors-v0.1-extended.json
node spec/verify.mjs spec/test-vectors-v0.1-extended.json
```

## AI Socket 治理與接續規格 v0.2（草案）

[繁體中文網頁](zh-tw/spec-v02.html) · [英文網頁](spec-v02.html)

[英文主版](spec/ai-socket-governance-and-succession-v0.2.md) · [完整繁體中文版](spec/ai-socket-governance-and-succession-v0.2.zh-TW.md) · [測試向量](spec/test-vectors-v0.2.json)

v0.1 假設本人一直存在，簽署的人也有權決定。v0.2 處理這些假設不成立的情況，例如破產、監護、死亡、合併、更換受託人，以及決定須由多人簽署或涉及利益衝突。它對應插座 ⑰ 與 ⑱，兩者都是待驗證的提案。兩者的由來見 47 案的[架構壓力測試報告](docs/architecture-stress-test.zh-TW.md)（[英文版](docs/architecture-stress-test.md)）。

測試向量包含 122 組正向案例與 72 組必須拒絕的錯誤輸入。兩套獨立撰寫的查驗程式會各自執行全部測試，並檢查紀錄順序、重複紀錄與無關欄位都不影響結果。

```sh
python3 -B spec/verify_v02.py
node spec/verify_v02.mjs
```

[擴充測試集](spec/test-vectors-v0.2-extended.json)另有 1,081 組正向案例與 214 組錯誤輸入。[覆蓋與減法診斷報告](docs/test-vector-subtraction-analysis.zh-TW.md)（[英文版](docs/test-vector-subtraction-analysis.md)）說明測試保護了什麼、沒有保護什麼，以及最小核心案例。

```sh
python3 -B spec/verify_v02.py spec/test-vectors-v0.2-extended.json
node spec/verify_v02.mjs spec/test-vectors-v0.2-extended.json
```

兩套程式結果一致，表示規格可以被一致地實作，不表示規則合法或已涵蓋所有情況。本草案補充 v0.1，不取代 v0.1，也不構成法律意見。

## AI Socket 資料自主保管與遷移規格 v0.3（草案）

[繁體中文網頁](zh-tw/spec-v03.html) · [英文網頁](spec-v03.html)

[英文主版](spec/ai-socket-data-custody-and-portability-v0.3.md) · [完整繁體中文版](spec/ai-socket-data-custody-and-portability-v0.3.zh-TW.md) · [測試向量](spec/test-vectors-v0.3.json)

受託保管密封收據，就可以打開來看嗎？保管授權只涵蓋保管。v0.3 草案依據另行核實的現行授權，逐項檢查誰可以保管、閱讀、使用或出示指定資料。復原備份也不能讓已撤回的權限重新生效。另外兩項查驗會比對實際復原的版本和最後確認存入的版本，並檢查業者揭露的資料中有無共同控制關係。結果取決於提供的紀錄，無法證明業者公正。

兩套查驗器各自驗算六種情境中的 53 組案例，並拒絕 30 組錯誤輸入。

```sh
python3 -B spec/verify_v03.py
node spec/verify_v03.mjs
```

## 本機預覽

可以直接用瀏覽器開啟 `zh-tw/index.html`（繁中）或 `index.html`（英文）。若要模擬 GitHub Pages 的專案子路徑，請在專案根目錄執行下列指令。預覽工具只需要 Python 3 標準函式庫。

```sh
python3 tools/preview.py
```

開啟[繁中首頁](http://127.0.0.1:8000/ai-socket/zh-tw/)或[英文首頁](http://127.0.0.1:8000/ai-socket/)，按 `Ctrl+C` 停止。連接埠若已被使用，可執行 `python3 tools/preview.py --port 8080`，改用指令輸出的網址。預覽只監聽本機，僅提供下表中的網頁和資產。

| 檔案 | 用途 |
| --- | --- |
| `index.html` | 一頁介紹：AI Socket 是什麼、為什麼需要、目前的成果與界線，以及各類讀者從哪裡開始 |
| `assets/cases.js` | 把首頁的舊書籤（`index.html#case-01` 至 `#case-14`、`#case-picker`、`#records`）轉到 `questions.html` 的對應案例 |
| `framework.html` | 主體與角色的正式定義、五個治理作用域、18 個插座與跨層標準治理架構（＋1）、多家 AI 兩輪挑錯後的六項爭端取捨、四種授權與 48 個檢查項 |
| `spec.html` | v0.1 證據查驗規格全文（共 11 節，含雙軸判讀、防超譯檢查與 2026-12-25 Muse 實測紀要） |
| `spec-v02.html` | v0.2 治理與接續規格全文（共 12 節） |
| `spec-v03.html` | v0.3 資料自主保管與遷移規格全文（共 9 節）。主選單的「規格」連到 v0.1，三份規格可在頁首互相切換 |
| `lab.html`、`assets/lab.js` | 清單篩選、推論採用權切換與 81 組評分組合的窮舉驗算 |
| `questions.html` | 十五個案例分成四組，每案包含故事、可展開的三步查證與相關插座。另有收據保管與存證、產品實測對照、私密資訊、衍生記憶與反推風險 |
| `essays.html` | 分輯目錄與 22 篇導讀，可用 `#essay-01` 到 `#essay-22` 定位 |
| `zh-tw/` | 上述八個 HTML 頁面的繁體中文版，共用根目錄的 `assets/` |
| `assets/site.css`、`assets/mark.svg`、`assets/hero.webp` | 全站版面、手機與列印樣式、站台識別與首頁插圖 |

網站提供英文與繁體中文兩個版本，使用站內相對路徑和本機資產，無建置步驟、外部套件或追蹤器。關閉 JavaScript 仍可閱讀導讀、架構、規格與實驗結果。

## 驗證

```sh
python3 -B tools/check.py
```

這個離線檢查涵蓋中英文共 16 頁與雙向語言切換，也會逐字比對 v0.1、v0.2、v0.3 三份規格的中英文網頁與各自的 Markdown 正文，確認案例分組與十五案的結構完整、舊案例書籤轉到正確位置、連往插座定義的文字與架構頁的正式名稱一致，並以 `spec/verify.py`、`spec/verify_v02.py` 與 `spec/verify_v03.py` 執行全部五份測試向量（1,484 組有效案例與 367 組錯誤輸入）。Node.js 版本須另外執行 `node spec/verify.mjs`、`node spec/verify_v02.mjs` 與 `node spec/verify_v03.mjs`。v0.1 與 v0.2 的擴充測試集請依上方指令執行。程式會在記憶體中向預覽程式送出 HTTP 請求，檢查子路徑、檔案回應、站內連結、錨點、18＋1 索引、導讀與檢查項數量，並用 Python 獨立枚舉課表和評分。外部資料來源只核對 HTTPS 網址與網域，不連線、不啟動瀏覽器。新增頁面或資產時，請同步更新 `tools/preview.py` 中的 `SITE_PAGES` 或 `FILES`。主選單項目則列在 `NAV_PAGES`。

### 操作驗收

1. 用手機和桌面寬度開啟中英文各頁，檢查導覽、語言切換與標題沒有被截斷。在案例頁從各組各跳到一個案例，打開三步查證。開啟 `index.html#case-11`，確認會跳到 `questions.html#insolvency-takeover`。在規格頁切換 v0.1、v0.2、v0.3，並開啟 v0.3 第 7 節的範例。從第二輯目錄跳到第 17 篇，再用「回篇目」返回。關閉 JavaScript 後確認各頁仍可閱讀。
2. 在「互動實驗」逐步套用條件，清單數量依序為 64、19、2、1（ABCD）。未授權採用推論時兩組範例皆維持 ABC（讀取評分 0 次）；勾選授權後依序為 BDC 與 BDA（各讀取 4 次）；同分時皆為 ABC 但讀取次數不同。
3. 按「逐組驗算並看分布」，81 組中應有 66 組改變、15 組相同、共 23 種排法，未授權與授權累計分別讀取 0 次與 324 次。

## GitHub Pages 發布方式

專案為 `ianTPE/ai-socket`。`main` 保存原始碼、說明和本機工具，`gh-pages` 只放公開網站。兩個分支分開更新。本機預覽與驗證都不需要 GitHub 帳號。

1. 先在 `main` 完成驗證並提交變更。將根目錄的八個英文 HTML、`zh-tw/` 下的八個繁中 HTML、`assets/` 與 `.nojekyll` 同步到 `gh-pages` 的根目錄，確認差異後提交並推送該分支。
2. 首次設定時，在專案的 Settings → Pages 選擇 Deploy from a branch，指定 `gh-pages` 與 `/ (root)`，再儲存。
3. 部署完成後，從上方的網站連結開啟首頁，重測 `questions.html#dual-trust`、`framework.html#adoption`、`essays.html#essay-22`、`lab.html#ranking`、`spec.html#section-11`、`spec-v02.html#section-12`、`spec-v03.html#section-9` 與圖片載入，並檢查繁中對應頁面與語言切換。保留相對路徑和既有錨點，讓分享過的連結持續有效。

Copyright (c) 2026 Ian (ianTPE). AI Socket Original Research. All rights reserved.
