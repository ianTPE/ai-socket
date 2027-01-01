# AI Socket（AI 插座）治理權與主體接續規格 v0.2

**獨立研究技術規格 · 工作草案 · 2026-12-27**

**作者** Ian Chou (ianTPE) · **繁體中文完整對照版** · [英文主版](ai-socket-governance-and-succession-v0.2.md)

Copyright (c) 2026 Ian Chou (ianTPE). AI Socket Original Research. Licensed under CC BY-NC-ND 4.0.

## 1. 範圍與狀態

[證據查驗規格 v0.1](ai-socket-evidence-verification-v0.1.zh-TW.md) 處理的問題是，有哪些證據支持「本人核准了某一項決定」。它假設本人仍然存在、識別碼仍屬於本人，而且簽署的人有權決定。本草案檢驗這些假設，回答五個問題。

| 查詢 | 問題 |
| --- | --- |
| `action` | 這個人此時能否為這個治理單位執行這項行為？ |
| `enforcement` | 哪些執行者已經實際停止接受舊權限？ |
| `receipt` | 舊收據是否仍可查驗？簽署之後，收據所屬的治理單位發生過哪些變動？ |
| `notice` | 關於一項變動，可以告訴相對人什麼？ |
| `decision` | 這項決定是否已為這個治理單位有效作成？ |

前四項對應插座 ⑰「主體變動與治理權接續」（Principal Status Change and Governance Succession）。第五項對應插座 ⑱「治理資格與集體決議」（Governance Capacity and Collective Decision）。已發布的[架構](../zh-tw/framework.html#sockets)現為 18＋1，納入這兩個插座。兩者仍是提案，待外部法律與實務進一步驗證。v0.1 的判讀規則、測試向量與查驗器繼續有效，沒有變動。本草案補充 v0.1，不取代 v0.1。

第 3 至 7 節與第 10 節為規範性條文。第 1、2、8、9、11、12 節說明背景、示例、指引與限制。兩種語言的文字如有歧異，以英文版為準。「必須」表示必要條件，「可以」表示可選做法。

查驗器處理的是已整理成統一格式的證據。它不驗證文件真偽、不解讀法律或自然語言、不判斷任何人是否失能，也不決定行為在法律上是否有效。

## 2. 用語

| 用語 | 意義 |
| --- | --- |
| 本人（Principal） | 權利義務最終歸屬的法律主體，包括自然人與法人。信託的本人是受託人。 |
| 治理單位（Governance Unit） | 本人、行事資格，以及以該資格管理之財產的組合。同一本人可以有多個治理單位。為一個單位所作的授權，不及於其他單位。 |
| 治理權行使人（Governance Authority Holder） | 有權為某個治理單位行使權限的人，可能是本人、代表人或代管人。 |
| 受益人（Beneficiary） | 治理單位的財產必須為其利益而管理的人。受益人不能指示代理人。 |
| 綁定世代（Binding Epoch） | 用來區分同一識別碼先後主人的編號。識別碼例如門號或網域名稱。 |
| 執行者（Executor） | 控制某項資源，能夠執行或阻擋行為的主體或服務。 |
| 變動事件（Change Event） | 在某一時點生效的一項變動。它終止若干治理單位既有的權限，並為相同或其他治理單位建立新權限。 |

## 3. 符合性與處理順序

符合本規格的查驗器接收一個輸入物件，然後**拒絕**該輸入，或回傳一個輸出物件。拒絕屬於處理錯誤，與第 6、7 節定義的任何結果都不同，此時不回傳輸出物件。

1. 解析 JSON 文字。JSON 無效，或任何物件重複同一鍵名時，必須拒絕。
2. 依第 4、5 節檢查完整輸入，包括本次查詢用不到的紀錄。
3. 依第 6 節推導狀態。
4. 依第 7 節判讀查詢，並回傳該節定義的輸出物件。

結果只能取決於輸入。紀錄的順序、任何陣列內元素的順序，以及完全相同紀錄的重複出現，都不得改變輸出。查驗器不得讀取系統時鐘、網路或其他來源。

## 4. 共通的值規則

1. **物件**的成員必須與規定完全一致，所列成員一律必填。唯一的例外是 `context` 的成員（第 5.2 節）。其他情況下，缺少或多出成員都必須拒絕。
2. **識別值與文字**是 JSON 字串，至少包含一個不屬於 Unicode `White_Space` 與 `U+001C`–`U+001F` 的字元。比對時逐字區分大小寫，不刪除頭尾空白，也不作正規化。
3. **時間**是同一時間基準上的非負 JSON 整數。**次數**與**世代**是至少為 1 的 JSON 整數。布林值、帶小數或指數寫法的數字都必須拒絕。
4. **可為空值**的成員接受 JSON `null` 或所列型別。其他成員一律不接受 `null`。
5. 以 `from`／`until` 表示的**期間**包含 `from`，不包含 `until`。`until` 為 `null` 表示沒有記錄結束時間。`until` 未大於 `from` 的期間必須拒絕。
6. **單一時點的事件**在記錄的時間生效。記錄為時間 10 的事件，在查詢時間為 10 時已經發生。
7. **列舉值**必須與所列字串完全相同。
8. 標示為**不得重複**的陣列，不得含有兩個相等的元素。其他陣列可以重複。陣列順序沒有意義。
9. JSON 值是否**相等**，不看物件成員的順序，但要看陣列順序。
10. **排序**一律由小到大。字串依 Unicode 碼位比較，整數依數值比較。

## 5. 輸入

輸入是一個物件，恰有 `query` 與 `context` 兩個成員。

### 5.1 共用物件

**治理單位（unit）**恰有四個成員。四個成員全部相等，才是同一個治理單位。

| 成員 | 型別 | 意義 |
| --- | --- | --- |
| `principal` | 文字 | 本人的識別碼 |
| `epoch` | 世代 | 該識別碼的綁定世代 |
| `capacity` | 文字 | 本人的行事資格，例如 `own` 或 `trustee` |
| `estate` | 文字 | 以該資格管理的財產，例如 `own` 或 `trust-A` |

資格與財產的標籤必須中性，不得透露失能、疾病、破產或家庭事由。

**權限項目（entry）**記錄某個人為某個治理單位持有哪些權限，恰有四個成員。

| 成員 | 型別 | 意義 |
| --- | --- | --- |
| `unit` | 治理單位 | 權限所屬的治理單位 |
| `holder` | 文字 | 持有權限的人 |
| `relation` | `self`、`representative` 或 `custodian` | `self` 表示本人親自行使。`custodian` 只保管並出示收據。 |
| `powers` | 權限陣列，不得為空，不得重複 | 見下列清單 |

八種**權限**為 `commit`、`change_rules`、`daily_essential`、`read_general`、`read_private`、`present_receipt`、`use_data` 與 `halt`。

- `commit` 包括新契約、付款與處分。
- `daily_essential` 只包括事先為該單位列出的日常必需事項。
- `read_private` 包括日記、對話等非財產的私密紀錄。
- `use_data` 包括對已保存的資料進行新的處理或推論。
- `halt` 是要求暫停該單位。

`powers` 含有 `read_private`，但 `relation` 不是 `self` 時，必須拒絕。`custodian` 項目含有 `present_receipt` 以外的權限時，也必須拒絕。

### 5.2 背景紀錄

`context` 是一個物件，可以包含下列十五個成員中的任何幾個。每個成員都是由所述形式的物件組成的陣列。未出現的成員視同空陣列。出現其他成員名稱時必須拒絕。

「鍵」用來識別一筆紀錄。同一陣列中鍵相等的兩筆紀錄，所有成員都必須相等，重複出現沒有作用。若兩者不同，必須拒絕該輸入。鍵為「無」時，相等的紀錄視為重複，不相等的紀錄就是不同的紀錄。

| 陣列 | 成員 | 鍵 |
| --- | --- | --- |
| `bindings` | `principal` 文字、`epoch` 世代、`bound_from` 時間、`ended_at` 時間（可為空值） | `principal`、`epoch` |
| `authority` | 權限項目的四個成員。表示任何變動事件之前已有的權限。 | 無 |
| `events` | 見第 5.3 節 | `event_id` |
| `acknowledgments` | `event_id` 文字、`executor` 文字、`known_at` 時間（可為空值）、`enforced_at` 時間（可為空值）、`refusal` 文字（可為空值） | `event_id`、`executor` |
| `openings` | `opening_id` 文字、`unit` 治理單位、`grantee` 文字、`objects` 文字陣列（不得為空，不得重複）、`basis` 為 `court_order`、`prior_authorization`、`statutory`、`emergency_care` 之一、`reference` 文字、`from` 時間、`until` 時間 | `opening_id` |
| `designations` | `unit` 治理單位、`contact` 文字、`designated_at` 時間、`max_duration` 次數（採用共同時間基準的單位） | `unit`、`contact` |
| `holds` | `hold_id` 文字、`unit` 治理單位、`requested_by` 文字、`from` 時間、`until` 時間、`filing` 文字（可為空值）、`lifted_at` 時間（可為空值） | `hold_id` |
| `locks` | `lock_id` 文字、`data_id` 文字、`purposes` 文字陣列（不得重複） | `lock_id` |
| `reauthorizations` | `lock_id` 文字、`unit` 治理單位、`purpose` 文字、`reference` 文字、`from` 時間、`until` 時間（可為空值） | 無 |
| `beneficiaries` | `unit` 治理單位、`beneficiary` 文字 | 無 |
| `receipts` | `receipt_id` 文字、`unit` 治理單位、`signed_at` 時間、`signature` 為 `valid`、`invalid`、`unverified` 之一 | `receipt_id` |
| `decisions` | 見第 5.4 節 | `decision_id`、`unit` |
| `offices` | `unit` 治理單位、`office` 文字、`person` 文字、`from` 時間、`until` 時間（可為空值） | 無 |
| `answers` | `decision_id` 文字、`unit` 治理單位、`terms` 文字、`person` 文字、`office` 文字、`answer` 為 `approve`、`decline` 之一、`answered_at` 時間 | 無 |
| `consents` | `decision_id` 文字、`unit` 治理單位、`terms` 文字、`kind` 同意類別、`reference` 文字、`granted_at` 時間 | 無 |

五種**同意類別**為 `beneficiary`、`supervisor`、`court`、`principal` 與 `statutory_exception`。

其他限制如下。

1. **綁定。** `ended_at` 不是空值時，必須大於 `bound_from`。同一 `principal` 的兩筆綁定，世代分別為 *m* 與 *n* 且 *m* < *n* 時，世代 *m* 的 `ended_at` 不得為空值，也不得大於世代 *n* 的 `bound_from`。
2. **執行者回覆。** `enforced_at` 不是空值時，`known_at` 也不得為空值，且不得大於 `enforced_at`。`refusal` 不是空值時，`known_at` 不得為空值，`enforced_at` 必須為空值。
3. **暫停。** `lifted_at` 不是空值時，不得小於 `from`。

`openings` 的期間一定有終點。其 `until` 不可為空值，因此沒有期限的開啟屬於無效輸入。

### 5.3 變動事件

所有變動不論法律原因，一律使用同一格式。

| 成員 | 型別 | 意義 |
| --- | --- | --- |
| `event_id` | 文字 | 事件識別碼 |
| `event_type` | `majority`、`guardianship`、`insolvency`、`death`、`merger`、`division`、`separation`、`extinction`、`trustee_change`、`other` 之一 | 只供說明 |
| `issuer` | 文字 | 出具依據文件的機關或人 |
| `reference` | 文字 | 依據文件的參照 |
| `private_reason` | 文字（可為空值） | 不得揭露的事由 |
| `effective_at` | 時間 | 變動在法律上生效的時間 |
| `published_at` | 時間（可為空值） | 官方公告的時間 |
| `follows` | 文字陣列，不得重複 | 本事件所承接的先前事件識別碼 |
| `replaces` | 治理單位陣列，不得為空，不得重複 | 既有權限因此終止的治理單位 |
| `establishes` | 權限項目陣列，不得重複 | 開始生效的權限。可以為空。 |

`event_type`、`issuer`、`reference` 與 `private_reason` 不得影響任何輸出。

`follows` 中的每個識別碼，都必須指向 `context.events` 中的事件，且該事件的 `effective_at` 必須嚴格小於承接它的事件，否則必須拒絕輸入。這也排除了循環與自我參照。

事件會終止 `replaces` 中每個治理單位的**全部**權限項目。仍保留部分權限的人，必須在 `establishes` 中重新列出。例如，監護事件可以把監護人列為 `representative`，同時把受監護人列為 `self`，並保留 `read_private` 與 `daily_essential`。

### 5.4 決定紀錄

| 成員 | 型別 | 意義 |
| --- | --- | --- |
| `decision_id` | 文字 | 決定的識別碼 |
| `unit` | 治理單位 | 該決定所屬的治理單位 |
| `terms` | 文字 | 固定指向完整條件的識別值 |
| `counterparties` | 治理單位陣列，不得重複 | 交易另一方的治理單位。可以為空。 |
| `recused` | 文字陣列，不得重複 | 必須迴避的人 |
| `rule` | 物件 | 下列決定規則 |

`rule` 恰有五個成員。

| 成員 | 型別 | 意義 |
| --- | --- | --- |
| `offices` | 文字陣列，不得為空，不得重複 | 可以表示意見的職務 |
| `mandatory` | 文字陣列，不得重複 | 不可缺少其核准的職務。每一項都必須出現在 `offices` 中。可以為空。 |
| `threshold` | 次數 | 核准職務的最低數量。不得大於 `offices` 的數量。 |
| `allow_same_person` | 布林值 | 是否允許一個人為多個職務提供核准 |
| `curing_consents` | 同意類別陣列，不得重複 | 適用規則接受哪些同意來排除利益衝突。可以為空。 |

交易雙方都須作成決定時，每個治理單位各記一筆決定。兩筆可以共用同一個 `decision_id`。

單獨行事的自然人，可以用一個職務表示，將該職務列為不可缺少，門檻設為 1。共同本人可以各用一個職務表示。

### 5.5 查詢

每項查詢都有 `type` 與時間 `at`。成員必須與下表完全一致。

| `type` | `type` 與 `at` 以外的成員 |
| --- | --- |
| `action` | `unit` 治理單位、`actor` 文字、`action` 為第 7.1 節九種行為之一、`object` 文字（可為空值）、`purpose` 文字（可為空值）、`executor` 文字 |
| `enforcement` | `event_id` 文字、`executors` 文字陣列（不得為空，不得重複） |
| `receipt` | `receipt_id` 文字 |
| `notice` | `event_id` 文字 |
| `decision` | `decision_id` 文字、`unit` 治理單位 |

在 `action` 查詢中，`read_private` 與 `use_data` 的 `object` 必須是文字，其他行為必須是 `null`。`use_data` 的 `purpose` 必須是文字，其他行為必須是 `null`。

`enforcement`、`receipt`、`notice` 或 `decision` 查詢所指的事件、收據或決定不在背景紀錄中時，必須拒絕輸入。決定須同時以 `decision_id` 與 `unit` 尋找。

其他參照不必找得到對象。指向不存在事件的執行者回覆、指向不存在鎖定的重新授權，以及指向不存在決定的答覆或同意，都屬於有效輸入，但不產生作用。

## 6. 推導狀態

下列定義都以某一時間 *t* 為準。

### 6.1 已綁定的治理單位

某筆綁定的 `principal` 與 `epoch` 和治理單位相同、`bound_from <= t`，且 `ended_at` 為空值或 `t < ended_at` 時，該單位在 *t* **已綁定**。找不到對應綁定的單位視為未綁定。

### 6.2 已生效的事件與有爭議的事件

`effective_at <= t` 的事件，在 *t* **已生效**。

事件**涉及**其 `replaces` 中的每個治理單位，以及 `establishes` 中每個權限項目的治理單位。

事件 *f* 的 `follows` 列有事件 *e*，或列有 *e* 的另一個後代時，*f* 是 *e* 的**後代**。兩個事件中有一個是另一個的後代時，兩者**有承接關係**。

兩個不同的已生效事件沒有承接關係，而且至少有一個事件的 `replaces` 含有另一個事件所涉及的治理單位時，兩者互相**衝突**。

在 *t* **有爭議**的事件，包括所有與其他已生效事件衝突的已生效事件，以及有爭議事件的所有已生效後代。

有爭議的事件涉及某個治理單位時，該單位在 *t* **處於爭議中**。

查驗器不得以時間、數量、出具機關或事件類型解決爭議。同時承接衝突雙方的事件，本身也有爭議。有權機關解決爭議後，由整理證據的人另行提出一份不含被駁回事件的新摘錄。

### 6.3 確定狀態

*t* 的**確定狀態**是一組權限項目，每一項都附有來源。

1. 先列入 `authority` 的每筆紀錄，來源為「初始」。
2. 取出已生效且沒有爭議的事件，依 `effective_at` 由早到晚處理。時間相同的事件可以依任何順序處理。
3. 處理每個事件時，先移除治理單位列於 `replaces` 的每個權限項目，再加入 `establishes` 的每個項目，並以該事件為來源。

因爭議而排除的事件，對確定狀態沒有作用。

確定狀態含有治理單位、`holder` 與權限都相符的項目時，該人對該單位**持有**該權限。持有 `present_receipt`、`read_general` 其中一項或兩項的人，就持有 `read_receipt` 這項行為。

### 6.4 失去權限

依第 6.3 節，從步驟 1 的狀態開始，加上步驟 2 每處理一個事件後的狀態，形成一個序列。若該人最後未持有權限，則在這個序列中，最後一次由「持有」變為「未持有」的事件就是**失權事件**。若該人在序列中從未持有該權限，就沒有失權事件。

### 6.5 指定聯絡人

本人可以事先指定緊急聯絡人，供有權機關裁定之前使用。某筆紀錄的 `unit` 與 `contact` 相符、`designated_at <= t`，而且在 *t* 沒有任何已生效事件的 `replaces` 列有該單位時，該聯絡人的指定在 *t* **可用**。有爭議的事件也計入。

### 6.6 暫停

暫停在其 `from` 時間至少符合下列一項條件時**有效**。

- 要求者在當時的確定狀態中，對該單位持有 `halt`。
- 要求者對該單位的指定在當時可用。

有效的暫停從 `from` 開始（包含該時間），到終點為止（不包含該時間）。終點是下列時間中最早的一個。

1. `until`
2. `lifted_at`，但須不是空值
3. 取代該單位且 `effective_at > from` 的事件中，最早的 `effective_at`。有爭議的事件也計入。
4. `from + max_duration`，但只在要求者於 `from` 未持有 `halt`，且 `filing` 為空值時適用

暫停有效且 *t* 落在上述期間內時，該暫停在 *t* **生效中**。依第四項限制，除非有證據顯示已向法院或其他有權機關提出聲請，否則聯絡人的暫停會到期。`filing` 記錄該項證據的參照。

## 7. 判讀

### 7.1 行為

九種**行為**包括第 5.1 節的八種權限與 `read_receipt`。每種行為都需要同名的權限。`read_receipt` 依第 6.3 節最後一段認定。

輸出恰有 `outcome`、`reason` 與 `basis` 三個成員。`basis` 是經過排序且不重複的紀錄識別碼陣列。以時間 `at` 依序執行下列步驟，並**在第一個得出結果的步驟停止**。

**步驟 1. 端點。** 治理單位未綁定，且行為不是 `present_receipt` 或 `read_receipt` 時，回傳 `refused`、`endpoint_not_bound`、`[]`。

**步驟 2. 直接許可。**

- 行為是 `read_private` 時，某筆開啟的 `unit` 與查詢相同、`grantee` 是行為人、`objects` 含有查詢的 `object`，且 `from <= at < until`，該筆開啟就適用。有任何開啟適用時，回傳 `permitted`、`opening`，以及所有適用開啟的 `opening_id`。
- 行為是 `halt`，且行為人對該單位的指定可用時，回傳 `permitted`、`designated_contact`、`[]`。
- 行為是 `read_receipt`，且某筆受益人紀錄的 `unit` 與查詢相同並列有行為人時，回傳 `permitted`、`beneficiary`、`[]`。

**步驟 3. 有爭議的接續。** 只有在治理單位處於爭議中，且行為是 `commit`、`change_rules`、`read_general`、`read_private` 或 `use_data` 時，才適用本步驟。檢查行為人是否在確定狀態中持有該權限，或在有爭議事件所建立、單位與權限都相符的項目中列為 `holder`。

- 若是，回傳 `suspended`、`disputed_succession`，以及涉及該單位的所有有爭議事件的 `event_id`。
- 若否，回傳 `refused`、`no_authority`、`[]`。

其他行為繼續依確定狀態判斷。

**步驟 4. 權限。** 行為人未持有權限時，找出失權事件。

- 沒有失權事件時，回傳 `refused`、`no_authority`、`[]`。
- 有失權事件時，讀取查詢所列 `executor` 對該事件的回覆，並回傳第一個符合的列。`basis` 含有失權事件的 `event_id`。沒有回覆時，視為三個可為空值的成員都是空值。

| 條件 | `outcome` | `reason` |
| --- | --- | --- |
| `enforced_at` 不是空值，且 `enforced_at <= at` | `refused` | `authority_ended` |
| `known_at` 不是空值，且 `known_at <= at` | `executed_after_notice` | `known_not_enforced` |
| 事件的 `published_at` 不是空值，且 `published_at <= at` | `executed_effect_pending` | `published_not_known` |
| 其他情況 | `executed_effect_pending` | `effective_not_known` |

對後續事件的回覆，不算是對失權事件的回覆。

**步驟 5. 承認。** 從確定狀態收集治理單位與查詢相同、`holder` 是行為人，且含有所需權限的每個項目。某個項目的來源是一個事件，而查詢所列的 `executor` 對該事件的回覆中 `refusal` 不是空值，且 `known_at <= at` 時，該項目**未獲承認**。收集到的項目全部未獲承認時，回傳 `suspended`、`recognition_refused`，以及各項目來源的 `event_id`。否則排除未獲承認的項目，繼續下一步。

**步驟 6. 暫停。** 行為是 `commit` 或 `change_rules`，且該單位至少有一項暫停生效中時，回傳 `suspended`、`hold`，以及該單位所有生效中暫停的 `hold_id`。

**步驟 7. 用途鎖定。** 行為是 `use_data` 時，取出 `data_id` 等於查詢 `object` 的每項鎖定。鎖定的 `purposes` 含有查詢的 `purpose` 時，該項鎖定獲得滿足。某筆重新授權的 `lock_id` 相同、`unit` 與 `purpose` 都和查詢相同、`from <= at`，且 `until` 為空值或 `at < until` 時，該項鎖定也獲得滿足。有任何鎖定未獲滿足時，回傳 `refused`、`purpose_locked`，以及所有未獲滿足鎖定的 `lock_id`。鎖定附隨於資料，拘束任何持有資料的人，包括承受方。

**步驟 8.** 回傳 `permitted`、`authority`，以及步驟 5 之後剩餘各項目來源的 `event_id`。來源為初始的項目，不列入 `basis`。

五種結果的意義如下。

| `outcome` | 必要的處理 |
| --- | --- |
| `permitted` | 紀錄中的權限涵蓋這項行為。 |
| `refused` | 阻擋該行為，並記錄這次嘗試。 |
| `suspended` | 不再執行任何動作，轉由人工處理。 |
| `executed_effect_pending` | 權限已經終止，但沒有紀錄顯示這個執行者知悉。行為若已完成，應回報為「已執行，法律效力待定」。不得回報為已阻擋、有效或無效。 |
| `executed_after_notice` | 執行者已知悉變動，但沒有阻擋該行為。必須另行記錄，因為責任可能不同。 |

### 7.2 實際阻擋

對查詢中的每個執行者，讀取其對該事件的回覆，並採用第一個符合的 `status`。

| 條件 | `status` |
| --- | --- |
| `enforced_at` 不是空值，且 `enforced_at <= at` | `enforced` |
| `known_at` 不是空值、`known_at <= at`，且 `refusal` 不是空值 | `recognition_refused` |
| `known_at` 不是空值，且 `known_at <= at` | `known` |
| 其他情況，包括沒有回覆 | `unknown` |

輸出恰有兩個成員。`executors` 是物件陣列，每個受查詢的執行者各一筆，恰有 `executor` 與 `status`，並依 `executor` 排序。`fully_enforced` 是布林值。只有在事件於 `at` 已生效，且每個 `status` 都是 `enforced` 時，才是 `true`。

### 7.3 收據

輸出恰有 `verifiable`、`reason`、`succession` 與 `disputed` 四個成員。回傳第一個符合的列。

| 條件 | `verifiable` | `reason` |
| --- | --- | --- |
| `signed_at > at` | `false` | `not_yet_signed` |
| `signature` 是 `invalid` | `false` | `signature_invalid` |
| `signature` 是 `unverified` | `false` | `signature_unverified` |
| 治理單位在 `signed_at` 未綁定 | `false` | `not_bound_when_signed` |
| 其他情況 | `true` | `verified` |

`verifiable` 是 `false` 時，`succession` 是 `[]`，`disputed` 是 `false`。

`verifiable` 是 `true` 時，計算一組稱為**承受範圍**的治理單位。它從收據的治理單位開始。取出在 `at` 已生效、沒有爭議，且 `effective_at > signed_at` 的事件，先依 `effective_at`，再依 `event_id` 排序。事件取代了承受範圍中的至少一個單位時，把它的 `event_id` 加到 `succession` 尾端，從承受範圍移除被取代的單位，再加入 `establishes` 中每個項目的治理單位。`succession` 保留這個處理順序。最後的承受範圍中，有任何單位在 `at` 處於爭議中時，`disputed` 是 `true`，否則是 `false`。

簽署之後端點終止或本人消滅，不會使收據無法查驗。承受紀錄是附件，絕不改寫收據。

### 7.4 公告

輸出恰有 `available`、`effective_at`、`scope` 與 `disputed` 四個成員。

`published_at` 為空值或大於 `at` 時，四個成員依序為 `false`、`null`、`[]` 與 `false`。

否則 `available` 是 `true`，`effective_at` 採用事件的值。`scope` 為事件涉及的每個不同治理單位各列一個物件，依序按 `principal`、`epoch`、`capacity` 與 `estate` 排序。每個物件恰有 `unit` 與 `powers`。`powers` 是經過排序且不重複的陣列，只列出事件的 `establishes` 為該單位授予任何人的 `commit` 與 `present_receipt`，可以為空。事件在 `at` 有爭議時，`disputed` 是 `true`，否則是 `false`。

輸出不得包含行使人的身分、事件類型、出具機關、文件參照或私密事由。

### 7.5 決定

取出查詢所指 `decision_id` 與 `unit` 的決定紀錄。以 *R* 表示其規則。

**步驟 1. 可用的答覆。** 答覆符合下列全部條件時可用。

- `decision_id`、`unit` 與 `terms` 都和決定紀錄相同。
- `office` 列於 *R* 的 `offices`。
- `person` 不在 `recused` 中。
- `answered_at <= at`。
- 治理單位在 `answered_at` 已綁定。
- 某筆 `offices` 紀錄的 `unit`、`office` 與 `person` 都相同，且其期間包含 `answered_at`。

**步驟 2. 自相矛盾。** 同一人對同一職務同時有可用的 `approve` 與 `decline` 時，該人對該職務的答覆自相矛盾，全部排除。

**步驟 3. 職務結果。** 在剩餘答覆中，某個職務至少有一筆 `decline` 時，該職務為**拒絕**。至少有一筆 `approve` 且並非拒絕時，該職務為**核准**。

**步驟 4. 利益衝突。** `counterparties` 中有任何單位的 `principal` 與 `epoch` 都和查詢的單位相同時，存在利益衝突。同意紀錄的 `decision_id`、`unit` 與 `terms` 都和決定紀錄相同、`kind` 列於 `curing_consents`，且 `granted_at <= at` 時，該同意適用。沒有利益衝突時，`conflict` 的值是 `none`。有利益衝突且至少一項同意適用時，值是 `cured`。其他情況是 `unresolved`。

**步驟 5. 配對。** 能找到一組核准職務 *S*，包含每個 `mandatory` 職務、數量至少達到 `threshold`，並符合人員規則時，核准**足夠**。`allow_same_person` 是 `true` 時，沒有其他條件。若是 `false`，必須能為 *S* 中的每個職務各配對一個不同的人，且該人對該職務有剩餘的 `approve` 答覆。

**步驟 6. 狀態。** 回傳第一個符合的列。

| 條件 | `status` | `reason` |
| --- | --- | --- |
| 有 `mandatory` 職務拒絕 | `not_passed` | `mandatory_declined` |
| `offices` 的數量減去拒絕職務的數量，小於 `threshold` | `not_passed` | `threshold_unreachable` |
| `conflict` 是 `unresolved` | `conflict_unresolved` | `same_principal_both_sides` |
| 核准足夠 | `formed` | `requirements_met` |
| 若 `allow_same_person` 為 `true`，核准就會足夠 | `incomplete` | `distinct_persons_required` |
| 其他情況 | `incomplete` | `approvals_missing` |

拒絕優先於利益衝突，因為同意無法補正已被否決的決定。利益衝突優先於欠缺核准，因為增加簽署無法排除衝突。

輸出恰有七個成員。

| 成員 | 值 |
| --- | --- |
| `status`、`reason` | 依步驟 6 |
| `conflict` | 依步驟 4 |
| `approved_offices`、`declined_offices` | 步驟 3 的結果，排序後的陣列 |
| `contradictory_offices` | 步驟 2 中答覆自相矛盾的職務，排序且不重複的陣列 |
| `basis` | `conflict` 是 `cured` 時，列出每項適用同意的 `reference`，排序且不重複。其他情況是 `[]` |

`incomplete` 與 `not_passed` 是決定規則的結果，不是證據矛盾。只有同一人自相矛盾的答覆，才會列在 `contradictory_offices`。

## 8. 完整示例

第一個示例中，行為發生在變動之後，但執行者尚未得知變動。

```json
{
  "query": {"type": "action", "at": 6, "unit": {"principal": "Shop", "epoch": 1, "capacity": "own", "estate": "own"}, "actor": "Kim", "action": "commit", "object": null, "purpose": null, "executor": "warehouse"},
  "context": {
    "bindings": [{"principal": "Shop", "epoch": 1, "bound_from": 0, "ended_at": null}],
    "authority": [{"unit": {"principal": "Shop", "epoch": 1, "capacity": "own", "estate": "own"}, "holder": "Kim", "relation": "representative", "powers": ["commit", "halt"]}],
    "events": [{"event_id": "E-1", "event_type": "other", "issuer": "court", "reference": "doc-9", "private_reason": null, "effective_at": 5, "published_at": 8, "follows": [], "replaces": [{"principal": "Shop", "epoch": 1, "capacity": "own", "estate": "own"}], "establishes": [{"unit": {"principal": "Shop", "epoch": 1, "capacity": "own", "estate": "own"}, "holder": "Lee", "relation": "representative", "powers": ["commit"]}]}]
  }
}
```

```json
{"outcome": "executed_effect_pending", "reason": "effective_not_known", "basis": ["E-1"]}
```

第二個示例的決定需要三名合夥人中的兩名同意。目前一人核准、一人拒絕，仍有可能達到門檻。

```json
{
  "query": {"type": "decision", "at": 9, "decision_id": "lease", "unit": {"principal": "Studio", "epoch": 1, "capacity": "own", "estate": "own"}},
  "context": {
    "bindings": [{"principal": "Studio", "epoch": 1, "bound_from": 0, "ended_at": null}],
    "decisions": [{"decision_id": "lease", "unit": {"principal": "Studio", "epoch": 1, "capacity": "own", "estate": "own"}, "terms": "t1", "counterparties": [], "recused": [], "rule": {"offices": ["p1", "p2", "p3"], "mandatory": [], "threshold": 2, "allow_same_person": false, "curing_consents": []}}],
    "offices": [
      {"unit": {"principal": "Studio", "epoch": 1, "capacity": "own", "estate": "own"}, "office": "p1", "person": "Ana", "from": 0, "until": null},
      {"unit": {"principal": "Studio", "epoch": 1, "capacity": "own", "estate": "own"}, "office": "p2", "person": "Bo", "from": 0, "until": null}
    ],
    "answers": [
      {"decision_id": "lease", "unit": {"principal": "Studio", "epoch": 1, "capacity": "own", "estate": "own"}, "terms": "t1", "person": "Ana", "office": "p1", "answer": "approve", "answered_at": 7},
      {"decision_id": "lease", "unit": {"principal": "Studio", "epoch": 1, "capacity": "own", "estate": "own"}, "terms": "t1", "person": "Bo", "office": "p2", "answer": "decline", "answered_at": 8}
    ]
  }
}
```

```json
{"status": "incomplete", "reason": "approvals_missing", "conflict": "none", "approved_offices": ["p1"], "declined_offices": ["p2"], "contradictory_offices": [], "basis": []}
```

## 9. 回報與證據整理

- **兩項檢查各自獨立。** 只有在 `action` 的結果是 `permitted`，且 `decision` 的狀態是 `formed` 時，才可以回報本人已核准某項承諾。兩者不能互相取代。搭配使用兩項查詢時，須確認兩者針對同一筆交易與同一組條件。`action` 查詢不含條件，查驗器無法發現兩者不符。
- **不得提前宣稱「已全面停止」。** `fully_enforced` 不是 `true` 時，不得回報舊權限已在各處停止。即使是 `true`，也只涵蓋查詢所列的執行者。
- **對外揭露。** 相對人詢問變動時，提供 `notice` 的輸出。相對人詢問決定時，只提供治理單位與 `status`。各職務的結果與自相矛盾的答覆只供內部使用。
- **私密紀錄。** 屬於 `read_private` 的紀錄，預設不對任何接管人開放。輸入中沒有「事前封存」欄位，因為保護不應取決於本人有沒有事先封存。每次依開啟讀取，都要記錄依據與參照。`emergency_care` 只能列出治療所需的最少資訊。法律允許未成年人的法定代理人閱讀這類紀錄時，以範圍有限的 `statutory` 開啟記錄該項權利。
- **答覆。** 提供答覆之前，先確認是誰作成。使用 v0.1 時，把每位簽署人分別當作 v0.1 的 `principal` 判讀。不得把單一簽署填為法人的核准。
- **識別碼。** 標記 `relation: "self"` 之前，須先確認該 `holder` 確實是這個識別碼在該綁定世代所對應的本人。查驗器不檢查這一點。識別碼轉給另一人時，必須提高世代。重新配發前的等待期不能取代世代。
- **信託財產。** 受託人管理的財產，不併入受託人自己的財產。受託人合併、破產或更換時，每個信託各列為一個治理單位。

## 10. 符合性測試

[測試向量檔](test-vectors-v0.2.json)是 UTF-8 編碼的 JSON。最外層物件恰有下列成員。

| 成員 | 值 |
| --- | --- |
| `version` | 字串 `"0.2"` |
| `date`、`copyright` | 文字 |
| `cases` | 物件陣列，不得為空。每個物件恰有 `id`、`description`、`input` 與 `expected` |
| `malformed` | 物件陣列，不得為空。每個物件有 `id`、`description`，以及 `input` 與 `input_text` 其中恰好一個 |

識別碼在兩個陣列中合計不得重複。`expected` 是完整的輸出物件，以 JSON 值比對，並計入陣列順序。在 `malformed` 中，`input` 是 JSON 值，`input_text` 是字串，必須依第 3 節當作 JSON 文字解析。查驗器必須拒絕每一筆格式錯誤的項目。

符合規格的實作還必須證明，下列改動不會改變任何輸出。

1. **順序。** 重新排列每個背景陣列中的紀錄，以及輸入內每個陣列的元素。相等的紀錄須以相同方式重新排列。
2. **重複。** 完整重複任何一筆背景紀錄。
3. **中立成員。** 把事件的 `event_type`、`issuer`、`reference` 與 `private_reason` 換成其他有效值。
4. **分離。** 對 `decision` 查詢，移除 `bindings`、`decisions`、`offices`、`answers` 與 `consents` 以外的所有背景陣列。對其他查詢，移除 `decisions`、`offices`、`answers` 與 `consents`。

各測試組涵蓋的差異如下。

| 組別 | 測試差異 |
| --- | --- |
| T1 | 法律生效、公告、執行者知悉與實際阻擋，包括離線的執行者 |
| T2 | 沒有開啟的私密紀錄，以及範圍與期間有限的開啟 |
| T3 | 合併後的用途鎖定 |
| T4 | 已終止或已轉配的端點，與舊收據對照 |
| T5 | 分割後的收據 |
| T6 | 同一治理單位有兩份沒有承接關係的接續文件 |
| T7 | 公告揭露的內容 |
| T8 | 裁定之前的緊急聯絡人 |
| T9 | 受託人管理多個信託時，更換其中一個信託的受託人 |
| S | 以同一事件格式表示成年、離婚分割、個人清算、死亡、法人消滅與拒絕承認 |
| Q | 利益衝突、會簽、拒絕、一人兼任兩職，以及受益人查閱 |
| R | 同一識別碼的先後主人 |

[Python 參考查驗器](verify_v02.py)只需要 Python 3 與標準函式庫，可以離線執行。請在專案根目錄執行。

```sh
python3 -B spec/verify_v02.py
```

[Node.js 參考查驗器](verify_v02.mjs)是依本規格英文版另外撰寫的獨立實作，只需要 Node.js 與內建模組，同樣可以離線執行。

```sh
node spec/verify_v02.mjs
```

兩套程式都可以另指定一份完整測試向量檔的路徑。成功時結束碼為零，資料無效或測試失敗時為非零。

## 11. 限制

- **輸入都是前提。** 查驗器無法發現偽造的法院裁定、不實的執行者回覆，或整理者漏列的事件、職務或規則。
- **法律效力仍待認定。** 善意相對人是否受保護、外國裁定是否獲得承認，以及某項同意是否確實排除利益衝突，都取決於準據法。`permitted` 與 `formed` 不表示有效、公平或合法。
- **隱藏的關係。** 利益衝突檢查只能找出雙方使用相同的本人識別碼與世代。它找不到關係企業、親屬或人頭。整理者若知道有這類人，可以列入 `recused`。
- **已經讀過的內容。** 終止權限無法使人忘記已讀內容。查驗器不能證明副本、衍生偏好或模型記憶已經清除，也不處理共同衍生記憶的分割。
- **歸屬。** 收據的承受紀錄只顯示哪些事件影響了所屬的治理單位，不決定由哪個承受方負擔義務。
- **長期規則。** 本草案不判讀前任主管設定的規則是否繼續有效。機關決議的規則，與主管依個人裁量設定的規則，可能需要不同處理。
- **暫停範圍與爭議覆核。** 第 6.6 節的暫停以整個治理單位為範圍，未細分單一標的或時段，且不同 `hold_id` 各自計算期限；同一事由重複送件的併案、核對誰批准 `lifted_at`，以及他人提出衝突文件導致在世本人 `read_private` 暫停時的快速覆核，須由外圍程序落實。
- **涵蓋範圍。** 這些測試來自一次壓力測試與一輪審閱。通過測試，不表示已涵蓋自然人與法人的所有情況。

## 12. 本草案檢驗的架構問題

[壓力測試報告](../docs/architecture-stress-test.zh-TW.md)把兩個問題留給可執行的測試回答。

1. **接管、合併或分割，以及消滅，能否共用同一事件格式？** 查驗器完全不需要讀取 `event_type`，就表示可以共用。第 10 節的第 3 項測試檢查這一點。若測試失敗，就支持拆開插座 ⑰。
2. **決定的作成是否需要獨立的結果？** 狀態不同的決定都具有有效的代理權限鏈，而且兩種判讀除了綁定之外不共用任何紀錄，就表示需要。Q 組與第 10 節的第 4 項測試檢查這一點。若只在插座 ① 增加欄位就能表達這些結果，則不需要插座 ⑱。

另一套只依本文撰寫的實作已重現每一項結果，架構也已將兩個插座列為提案。兩套程式結果一致，表示本文可以被一致地實作，不表示規則合法或完整。仍需要法律檢視，以及由沒看過本草案的人提出新案例。
