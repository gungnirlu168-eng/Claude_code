# fin-* 家族的財務資料處理規範

這份文件是整個個人理財 skill 家族(`fin-agent` 本身與所有 `fin-<capability>` 子 skill)共用的強制規範。任何新建或修改 `fin-*` skill 前,都要先讀過這份文件。

## 先引用通用原則

這份文件**延伸**、不重複定義 `skill-creator` 已訂的通用原則,完整內容見 [skill-creator/references/skill-structure-guide.md](../../skill-creator/references/skill-structure-guide.md) 的「敏感個人資料處理原則」一節。核心底線(摘要):

- 真實敏感資料不進這個 repo 的任何路徑(包含 `.dev/`),即使有 gitignore 保護也不行。
- 真實資料放在 repo 之外,由使用者在對話中明確指定路徑;scripts 只處理當下指定的路徑,不預設站內固定資料夾。
- `.dev/env/` 只存放金鑰/憑證,不是存放使用者實際財務資料的地方。
- 一旦這個 repo 曾經跟真實財務資料共存過,**每次 commit/push 前都要人工檢查 `git status`/`git diff`**——這個 repo 已連接 `origin` remote,不能只靠 gitignore 自動防護。

## 財務領域專屬規範

### 真實資料的存放路徑 — 待決

真實財務資料(帳戶餘額、交易紀錄、持股明細)要放在 repo 之外的哪個具體路徑,**目前還沒跟使用者確認**。這是刻意留白的待決項目,不是遺漏——留給第一個真的要處理真實資料的 `fin-<capability>` skill 建立時,再跟使用者確認具體路徑慣例,並回來更新這一節。

### 知識庫(`fin-agent/KB/`)

`fin-*` 家族共用,讀寫規則見 [../KB/README.md](../KB/README.md)。只放公開的講稿、方法與標的資料;帳戶、餘額、持股、成本、交易紀錄不得寫入,即使 KB 內容已被 gitignore。

### 測試固件

未來各 `fin-<capability>` skill 的 `.dev/tests/{input,output}` 一律使用假資料/合成數字(例如虛構的帳戶名稱、湊整的金額),禁止放真實數字或真實個人識別資訊。

### 共用慣例(待第一個子 skill 建立時補實質內容)

以下是先留的框架,等第一個 `fin-<capability>` skill 真的要建立時,再補具體規則:

- 幣別格式(例如預設 TWD,如何表示多幣別)
- 收支分類法(taxonomy),讓不同 `fin-<capability>` skill 之間的分類一致
- 日期/金額的呈現格式慣例

### 命名慣例

家族成員一律用 `fin-<capability>` 前綴(例如未來的 `fin-budget`、`fin-invest`、`fin-tax`),透過 `skill-creator` 建立,遵循三層式結構(見 `skill-structure-guide.md`)。建立後記得回來更新 [../SKILL.md](../SKILL.md) 的「家族成員清單」。
