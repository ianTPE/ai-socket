[English README](README.md) · [繁體中文網站](https://iantpe.github.io/ai-socket/zh-tw/) · [English website](https://iantpe.github.io/ai-socket/)

# AI Socket｜AI 插座

[研究架構](https://iantpe.github.io/ai-socket/zh-tw/framework.html) · [證據查驗規格 v0.1](https://iantpe.github.io/ai-socket/zh-tw/spec.html) · [九堂最小實驗課](https://iantpe.github.io/ai-socket/zh-tw/learn.html) · [隨筆導讀](https://iantpe.github.io/ai-socket/zh-tw/essays.html) · [互動實驗](https://iantpe.github.io/ai-socket/zh-tw/lab.html)

你的 AI 替你下了一筆單，錢已經扣了。平台說交易成立，AI 服務商說不關它的事，紀錄和規則全在別人的伺服器裡。你能馬上喊停、拿出證據、不必打三年官司就先止損，再拔掉插頭換一家 AI 嗎？

電力能走進每個家庭與小工廠，不只靠發電廠，還靠斷路器、電表與不綁廠商的標準插座——以及背後由法律強制的責任歸屬。AI 的智慧與功能商業市場自己會推進；**AI Socket 是一項獨立研究與規格草案（並非現成代追款服務）**，從三十年後的普及倒推今天還缺的五塊共同底座，並誠實劃開「協定介面能做的事」與「必須靠立法制度接手的事」：

- **事前斷路與候選留痕**：限制授權、少交資料、隨時喊停，並記錄候選來源防選項在入口被靜默過濾。
- **出事拿得出跨場域證據**：共用一張加鹽雙邊收據，兼顧法院、行政、監理、警方核驗與遮蔽機密後的輿論自清。
- **大小企業對等合作反欺壓**：公開自測即互通，鎖定審核與排序規則版本，防強索資料與轉人工無限期拖延。
- **自由選擇服務商無痛遷移**：門牌與收據保險箱獨立於服務商，就算舊廠商倒閉或鬧翻也能單方切換不斷鏈。
- **即時止損先賠與公共保底**：對接跨機構掛失止血、先行賠付、無辜第三人救濟、真人離線管道與中立標準治理。

## 從哪裡開始閱讀

- **看十六顆插座與兩半分工**　打開[研究架構](zh-tw/framework.html#blueprint)，看兩岸雙底座、[16 個邊界插座與跨層標準治理外框](zh-tw/framework.html#sockets)，以及[五家 AI 兩輪交叉討論後的六項明確取捨](zh-tw/framework.html#adoption)。
- **查驗可執行的證據規格**　閱讀 [AI Socket 證據查驗規格 v0.1](zh-tw/spec.html)，看程式如何分開判讀登記憑證答覆、獨立確認流程與代理人的超譯回報。
- **用最小情境親手測試失靈點**　不用登入任何商業產品，用[九堂入門課](zh-tw/learn.html)、[22 篇隨筆導讀](zh-tw/essays.html)與[攝影課排序實驗](zh-tw/lab.html#ranking)當顯微鏡，觀察委託越權、規則改版、退款斷鏈、推論偷改排序與更換服務商時，究竟哪個環節缺了證據或邊界；再到[未解問題](zh-tw/questions.html#cases)核對後續研究缺口。

## AI Socket 證據查驗規格 v0.1

[繁體中文網頁](zh-tw/spec.html) · [英文網頁](spec.html)

[英文主版](spec/ai-socket-evidence-verification-v0.1.md) 與[完整繁體中文版](spec/ai-socket-evidence-verification-v0.1.zh-TW.md) 是從整體架構抽出的第一份可機械查驗規格，分開查驗登記憑證的答覆與獨立確認流程的佐證，並檢查 AI 的回報是否超出當時可取得的證據。執行 `python3 -B spec/verify.py` 即可離線驗算 [19 個測試案例](spec/test-vectors-v0.1.json)、打亂紀錄順序及重複加入紀錄。下方的全站驗證也會執行這套檢查。

## 九堂最小實驗課（免登入的日常顯微鏡）

大型商務爭端與跨機構失靈，拆到最底層往往始於同一個小破口：誰獲准對外開口、誰真的答應、規則以哪一版為準、換一家 AI 時哪些限制與未結狀態會斷掉。九堂課借用日常約時間與付費預約當最小測試台；小安、對話、時段、訂單與操作結果皆為教學假設。第 1–4 課另標出 2026 年 12 月 25 日用兩個 Muse 帳號實測一次所見的現象，其餘產品僅依公開文件對照，未登入驗證，亦不假設各產品彼此串接。

1. 第 1–3 課對照 [Muse Network](https://about.fb.com/news/2026/12/muse-network-connect-your-muses-and-get-more-done-together/)，測試工作授權、資訊裁剪與中途喊停（插座 ③⑤⑧）。
2. 第 4–6 課比較 [Muse 分享規則](https://muse.ai/blog/how-we-built-muse-network)、[Google 日曆回覆](https://support.google.com/calendar/answer/37135?hl=zh-Hant)與 [Gmail 內建 Gemini 時段建議](https://support.google.com/mail/answer/16865189?hl=en)，拆開「有空、本人答應、依長期規則代答」的證據差異，並觀察推論如何在候選階段靜默篩掉選項（插座 ①②⑥⑫⑮）。
3. 第 7–9 課從[日曆付費預約](https://support.google.com/calendar/answer/13762729?hl=zh-Hant)看店家改規則或法規變動時該依哪一版查驗、取消與退款如何分開追蹤，以及換一家 AI 時如何乾淨交接規則與待辦（插座 ④⑦⑨⑩⑪⑬⑭⑯ 與跨層治理外框）。
4. 可直接分享指定課號網址（如 `zh-tw/learn.html#lesson-5`），切換語言會停留在同一課。作答只留在當前頁面，不寫入網址或資料庫。列印會展開九課與討論提示，建議使用 A4 直式並關閉瀏覽器頁首頁尾。

## 本機預覽

可以直接用瀏覽器開啟 `zh-tw/index.html`（繁中）或 `index.html`（英文）。若要模擬 GitHub Pages 的專案子路徑，請在專案根目錄執行下列指令。預覽工具只需要 Python 3 標準函式庫。

```sh
python3 tools/preview.py
```

開啟[繁中首頁](http://127.0.0.1:8000/ai-socket/zh-tw/)或[英文首頁](http://127.0.0.1:8000/ai-socket/)，按 `Ctrl+C` 停止。連接埠若已被使用，可執行 `python3 tools/preview.py --port 8080`，改用指令輸出的網址。預覽只監聽本機，僅提供下表中的網頁和資產。

| 檔案 | 用途 |
| --- | --- |
| `index.html` | 爭端情境開場、三條路線、九堂最小實驗課表與十六插座架構筆記 |
| `framework.html` | 整體架構藍圖（16 個邊界插座＋跨層標準治理外框）、五家 AI 兩輪挑錯與六項明確取捨、四種授權與 48 個檢查項 |
| `spec.html` | v0.1 證據查驗規格全文（共 11 節，雙軸判讀與防超譯檢查） |
| `learn.html`、`assets/learn.js` | 九堂最小實驗課、訊息與時段預演、換商交接回顧與列印 |
| `essays.html` | 分輯目錄與 22 篇導讀，可用 `#essay-01` 到 `#essay-22` 定位 |
| `lab.html`、`assets/lab.js` | 清單篩選、推論採用權切換與 81 組評分組合的窮舉驗算 |
| `questions.html` | 設計缺口、私密資訊、衍生記憶、反推風險與忠實義務測試 |
| `zh-tw/` | 上述七個 HTML 頁面的繁體中文版，共用根目錄的 `assets/` |
| `assets/site.css`、`assets/mark.svg`、`assets/hero.webp` | 全站版面、手機與列印樣式、站台識別與首頁插圖 |

網站提供英文與繁體中文兩個版本，使用站內相對路徑和本機資產，無建置步驟、外部套件或追蹤器。關閉 JavaScript 仍可閱讀每一課案例、導讀、架構與實驗結果。

## 驗證

```sh
python3 -B tools/check.py
```

這個離線檢查涵蓋中英文共 14 頁與雙向語言切換，也會比對兩種語言的規格網頁與各自的 Markdown 正文，並執行 `spec/verify.py` 的 19 組證據測試向量。程式會在記憶體中向預覽程式送出 HTTP 請求，檢查子路徑、檔案回應、站內連結、錨點、導讀與檢查項數量，並用 Python 獨立枚舉課表和評分。外部資料來源只核對 HTTPS 網址與網域，不連線、不啟動瀏覽器。新增頁面或資產時，請同步更新 `tools/preview.py` 中的 `SITE_PAGES` 或 `FILES`。

### 操作驗收

1. 用手機和桌面寬度開啟中英文各頁，檢查導覽、語言切換與標題沒有被截斷。從第二輯目錄跳到第 17 篇，再用「回篇目」返回。關閉 JavaScript 後確認各頁仍可閱讀。
2. 第一課按下「交給 AI」後出現對話、兩個開關與實測紀錄；切換「先給我看」與「可以說我要去面試」，再跳到第九課確認交接內容同步更新，按「重來一次」可重置。
3. 直達第五課並切換語言，應停留在同一課。比較三種做法下小安收到的時段差異與偏好提醒。
4. 在「互動實驗」逐步套用條件，清單數量依序為 64、19、2、1（ABCD）。未授權採用推論時兩組範例皆維持 ABC（讀取評分 0 次）；勾選授權後依序為 BDC 與 BDA（各讀取 4 次）；同分時皆為 ABC 但讀取次數不同。
5. 按「逐組驗算並看分布」，81 組中應有 66 組改變、15 組相同、共 23 種排法，未授權與授權累計分別讀取 0 次與 324 次。

## GitHub Pages 發布方式

專案為 `ianTPE/ai-socket`。`main` 保存原始碼、說明和本機工具，`gh-pages` 只放公開網站。兩個分支分開更新。本機預覽與驗證都不需要 GitHub 帳號。

1. 先在 `main` 完成驗證並提交變更。將根目錄的七個英文 HTML、`zh-tw/` 下的七個繁中 HTML、`assets/` 與 `.nojekyll` 同步到 `gh-pages` 的根目錄，確認差異後提交並推送該分支。
2. 首次設定時，在專案的 Settings → Pages 選擇 Deploy from a branch，指定 `gh-pages` 與 `/ (root)`，再儲存。
3. 部署完成後，從上方的網站連結開啟首頁，重測 `framework.html#adoption`、`learn.html#lesson-1`、`essays.html#essay-22`、`lab.html#ranking`、`spec.html#section-11` 與圖片載入，並檢查繁中對應頁面與語言切換。保留相對路徑和既有錨點，讓分享過的連結持續有效。

Copyright (c) 2026 Ian (ianTPE). AI Socket Original Research. All rights reserved.
