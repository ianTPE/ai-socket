# AI Socket｜AI 插座

[閱讀網站](https://iantpe.github.io/ai-socket/) · [隨筆導讀](https://iantpe.github.io/ai-socket/essays.html) · [互動實驗](https://iantpe.github.io/ai-socket/lab.html)

AI Socket 探討當每個人都有自己的 AI 替身，且替身還會跨出門外查資料、與別人的 AI 協調或面對握有後台規則的大機構時，人如何保住決定權。整體架構涵蓋「兩岸雙底座、跨主體互動橫樑、機構後台查核與社會法律底網」（對應 13 個插座）；第一階段先聚焦打穩左岸「人 → 單一 AI」的四種授權基線（48 個檢查項仍為工作假說）。三輯 22 篇均為按題目撰寫的導讀。

網站使用繁體中文、相對路徑、系統字型和本機圖檔。無建置步驟、外部套件、分析追蹤或網路 API。關閉 JavaScript 仍可閱讀所有導讀、實驗規則與結果。排序示範只用假資料，未接通日曆或模型，也不提供真正的資料隔離。

## 本機預覽

可以直接用瀏覽器開啟 `index.html`。若要模擬 GitHub Pages 的專案子路徑，請在專案根目錄執行下列指令。預覽工具只需要 Python 3 標準函式庫。

```sh
python3 tools/preview.py
```

開啟 [本機首頁](http://127.0.0.1:8000/ai-socket/)，按 `Ctrl+C` 停止。連接埠若已被使用，可執行 `python3 tools/preview.py --port 8080`，改用指令輸出的網址。預覽只監聽本機，僅提供下表中的網頁和資產。

| 檔案 | 用途 |
| --- | --- |
| `index.html` | 入口、閱讀路徑與研究現況 |
| `framework.html` | 整體架構藍圖（兩岸雙底座與 13 個插座）、第一階段四種授權基線、48 個檢查項與限制 |
| `essays.html` | 分輯目錄與 22 篇導讀，可用 `#essay-01` 到 `#essay-22` 定位 |
| `lab.html`、`assets/lab.js` | 清單篩選、授權切換與全部評分組合的驗算 |
| `questions.html` | 私密資訊、衍生記憶、反推風險及後續研究 |
| `assets/site.css` | 全站版面、手機與列印樣式 |
| `assets/mark.svg`、`assets/hero.webp` | 站台識別與首頁插圖 |

## 驗證

```sh
python3 -B tools/check.py
```

這個離線檢查會在記憶體中向預覽程式送出 HTTP 請求，檢查子路徑、檔案回應、連結、錨點、導讀與檢查項數量，並用 Python 獨立枚舉課表和評分。它不啟動瀏覽器。新增頁面或資產時，請同步更新 `tools/preview.py` 中的 `PAGES` 或 `FILES`。

### 操作驗收

1. 用手機和桌面寬度開啟各頁，檢查導覽與標題沒有被截斷。從第二輯目錄跳到第 17 篇，再用「回篇目」返回。關閉 JavaScript 後確認各頁仍可閱讀。
2. 在「互動實驗」逐步套用條件。清單數量應為 64、19、2、1，最後只剩 ABCD。
3. 未授權時改分數，前三名應維持 ABC，每次讀取評分 0 次。勾選授權，每次應讀取 4 次。兩個範例依序得到 BDC 和 BDA。
4. 將全部課程設為同分再切換授權。兩次都得到 ABC，但取用評分的次數不同。
5. 按「逐組驗算並看分布」。81 組中應有 66 組改變、15 組相同、23 種前三名排法。兩種條件累計分別讀取 0 次與 324 次。

## GitHub Pages 發布方式

專案為 `ianTPE/ai-socket`。`main` 保存原始碼、說明和本機工具，`gh-pages` 只放公開網站。兩個分支分開更新。本機預覽與驗證都不需要 GitHub 帳號。

1. 先在 `main` 完成驗證並提交變更。將五個 HTML、`assets/` 與 `.nojekyll` 同步到 `gh-pages` 的根目錄，確認差異後提交並推送該分支。
2. 首次設定時，在專案的 Settings → Pages 選擇 Deploy from a branch，指定 `gh-pages` 與 `/ (root)`，再儲存。
3. 部署完成後，從上方的網站連結開啟首頁，重測 `essays.html#essay-22`、`lab.html#ranking` 與圖片載入。保留相對路徑和既有文章錨點，讓分享過的連結持續有效。
