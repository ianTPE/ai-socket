[English README](README.md) · [繁體中文網站](https://iantpe.github.io/ai-socket/zh-tw/) · [English website](https://iantpe.github.io/ai-socket/)

# AI Socket｜AI 插座

[閱讀網站](https://iantpe.github.io/ai-socket/zh-tw/) · [隨筆導讀](https://iantpe.github.io/ai-socket/zh-tw/essays.html) · [互動實驗](https://iantpe.github.io/ai-socket/zh-tw/lab.html)

你和小安各有一個 AI。小安的 AI 回「週四可以」，表示小安有空，還是已經答應赴約？

AI 插座研究人如何把工作交給 AI，在需要自己決定的地方仍能說了算。可以從三條路線開始。

- **第一次認識**　打開[九堂入門課](zh-tw/learn.html)，看 AI 替你約小安時會先說什麼、不說什麼，再改兩個選擇比較結果。
- **我想深入理解**　從[隨筆導讀](zh-tw/essays.html)找生活案例，或到[攝影課實驗](zh-tw/lab.html#ranking)觀察誰決定了前三名。
- **我想參與研究**　先用[九堂課檢查我們的設計](zh-tw/questions.html#cases)，再看[研究架構](zh-tw/framework.html)。13 個插座對應不同環節，48 個檢查項仍是研究假說。

第 ⑪ 個插座「忠實義務與換一家 AI」新增了[主動維護主人利益](zh-tw/framework.html#loyalty)的功能提案。用[趕飛機的情境](zh-tw/questions.html#loyalty-test)比較不同主人的取捨，檢查 AI 能否在授權範圍內及時提醒、提出方案或代為執行。

## 怎麼帶這九堂課

每堂先看一個產品實例，點產品名稱可讀官方說明。小安、對話、時段、訂單與操作結果都是教學假設。第 1 課的「我們真的試過」和第 2–4 課的「實測一次」，是 2026 年 12 月 25 日用兩個 Muse 帳號約咖啡時看到的，每種情況只試過一次。其他產品沒有登入驗證。這些練習用來檢查 AI 插座的設計，也沒有假設幾款產品彼此串接。

1. 第 1–3 課從 [Muse Network](https://about.fb.com/news/2026/12/muse-network-connect-your-muses-and-get-more-done-together/) 開始。先請大家猜「我說幫我約，AI 會先問我嗎？」再按「交給 AI」，然後切換兩個開關，對回工作授權和資訊授權。推論授權留到第 5 課，記憶授權留到第 9 課。請兩人互換角色，討論誰能取消、誰能看到面試的事。
2. 第 4–6 課比較 [Muse 的分享規則](https://muse.ai/blog/how-we-built-muse-network)、[Google 日曆回覆](https://support.google.com/calendar/answer/37135?hl=zh-Hant)與 [Gmail 內建 Gemini 的時段建議](https://support.google.com/mail/answer/16865189?hl=en)。第 4 課比較「可以」背後的三種情況，找出是誰答應的。第 5 課切換三種做法，找出哪兩種讓小安收到完全相同的選項。
3. 第 7–9 課從[日曆付費預約](https://support.google.com/calendar/answer/13762729?hl=zh-Hant)談取消與退款。最後讀出本頁第一課選擇組成的交代，試著改寫給另一個 AI。打開「一起討論」找出還沒交代清楚的地方。
4. 可以分享指定課號的網址，例如 `zh-tw/learn.html#lesson-5`。選擇只留在目前頁面，分享網址不會帶走作答。第九課在尚未操作時使用第一課的預設值。列印會展開九課與帶討論提示，建議使用 A4 直式、關閉瀏覽器頁首頁尾。

課程與排序實驗只使用假資料，沒有串接模型、發送訊息或將選擇寫入資料庫。網站提供英文與繁體中文兩個版本，使用站內相對路徑和本機資產，無建置步驟、外部套件或追蹤器。關閉 JavaScript 仍可閱讀每一課的案例、導讀與實驗結果。

## AI Socket 證據查驗規格 v0.1

[繁體中文網頁](zh-tw/spec.html) · [英文網頁](spec.html)

[英文主版](spec/ai-socket-evidence-verification-v0.1.md) 與[完整繁體中文版](spec/ai-socket-evidence-verification-v0.1.zh-TW.md) 分開查驗登記憑證的答覆與獨立確認流程的佐證，並檢查 AI 的回報是否超出證據。執行 `python3 -B spec/verify.py` 即可離線驗算 [19 個測試案例](spec/test-vectors-v0.1.json)、打亂紀錄順序及重複加入紀錄。下方的全站驗證也會執行這套檢查。

## 本機預覽

可以直接用瀏覽器開啟 `zh-tw/index.html`（繁中）或 `index.html`（英文）。若要模擬 GitHub Pages 的專案子路徑，請在專案根目錄執行下列指令。預覽工具只需要 Python 3 標準函式庫。

```sh
python3 tools/preview.py
```

開啟[繁中首頁](http://127.0.0.1:8000/ai-socket/zh-tw/)或[英文首頁](http://127.0.0.1:8000/ai-socket/)，按 `Ctrl+C` 停止。連接埠若已被使用，可執行 `python3 tools/preview.py --port 8080`，改用指令輸出的網址。預覽只監聽本機，僅提供下表中的網頁和資產。

| 檔案 | 用途 |
| --- | --- |
| `index.html` | 三條閱讀路線、課表與可展開的研究筆記 |
| `learn.html`、`assets/learn.js` | 九堂實例課、訊息與時段預演、委託回顧、分課瀏覽與列印 |
| `framework.html` | 整體架構藍圖（兩岸雙底座與 13 個插座）、第一階段四種授權基線、48 個檢查項與限制 |
| `essays.html` | 分輯目錄與 22 篇導讀，可用 `#essay-01` 到 `#essay-22` 定位 |
| `lab.html`、`assets/lab.js` | 清單篩選、授權切換與全部評分組合的驗算 |
| `questions.html` | 九堂課帶出的四個設計缺口、私密資訊、衍生記憶、反推風險及後續研究 |
| `spec.html` | v0.1 證據查驗規格全文，共 11 節，含雙軸判讀與防超譯檢查 |
| `zh-tw/` | 上述七個 HTML 頁面的繁體中文版，共用根目錄的 `assets/` |
| `assets/site.css` | 全站版面、手機與列印樣式 |
| `assets/mark.svg`、`assets/hero.webp` | 站台識別與首頁插圖 |

## 驗證

```sh
python3 -B tools/check.py
```

這個離線檢查涵蓋中英文共 14 頁與雙向語言切換，也會比對兩種語言的規格網頁與各自的 Markdown 正文。程式會在記憶體中向預覽程式送出 HTTP 請求，檢查子路徑、檔案回應、站內連結、錨點、導讀與檢查項數量，並用 Python 獨立枚舉課表和評分。外部資料來源只核對 HTTPS 網址與網域，不連線、不啟動瀏覽器。新增頁面或資產時，請同步更新 `tools/preview.py` 中的 `SITE_PAGES` 或 `FILES`。

### 操作驗收

第一課一開始只有一句交代和「交給 AI」按鈕。按下後才出現兩個 AI 的對話、兩個開關和「我們真的試過」。打開「先給我看」，訊息移到「你的 AI 回你」，小安的 AI 變成還沒收到。打開「可以說我要去面試」，訊息多一句面試。按「重來一次」，結果收起，兩個開關關閉。跳到第九課確認交代同步更新。

從課表直達第五課，切換語言後應停留在同一課。只提上午時小安無法赴約，只提醒自己或不猜時小安都能選下午 3 點，兩次的偏好提醒不同。測試上一課、下一課與瀏覽器返回。

1. 用手機和桌面寬度開啟各頁，檢查導覽與標題沒有被截斷。從第二輯目錄跳到第 17 篇，再用「回篇目」返回。關閉 JavaScript 後確認各頁仍可閱讀。
2. 在「互動實驗」逐步套用條件。清單數量應為 64、19、2、1，最後只剩 ABCD。
3. 未授權時改分數，前三名應維持 ABC，每次讀取評分 0 次。勾選授權，每次應讀取 4 次。兩個範例依序得到 BDC 和 BDA。
4. 將全部課程設為同分再切換授權。兩次都得到 ABC，但取用評分的次數不同。
5. 按「逐組驗算並看分布」。81 組中應有 66 組改變、15 組相同、23 種前三名排法。兩種條件累計分別讀取 0 次與 324 次。

## GitHub Pages 發布方式

專案為 `ianTPE/ai-socket`。`main` 保存原始碼、說明和本機工具，`gh-pages` 只放公開網站。兩個分支分開更新。本機預覽與驗證都不需要 GitHub 帳號。

1. 先在 `main` 完成驗證並提交變更。將根目錄的七個英文 HTML、`zh-tw/` 下的七個繁中 HTML、`assets/` 與 `.nojekyll` 同步到 `gh-pages` 的根目錄，確認差異後提交並推送該分支。
2. 首次設定時，在專案的 Settings → Pages 選擇 Deploy from a branch，指定 `gh-pages` 與 `/ (root)`，再儲存。
3. 部署完成後，從上方的網站連結開啟首頁，重測 `learn.html#lesson-1`、`essays.html#essay-22`、`lab.html#ranking`、`spec.html#section-11` 與圖片載入，並檢查繁中對應頁面與語言切換。保留相對路徑和既有文章錨點，讓分享過的連結持續有效。

Copyright (c) 2026 Ian (ianTPE). AI Socket Original Research. All rights reserved.
