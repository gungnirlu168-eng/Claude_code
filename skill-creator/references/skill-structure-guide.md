# Skill 目錄結構規範(權威文件)

這份文件是這個 repo 裡所有 skill 的結構規範來源。`skill-creator` 的 Create/Update/Validate 流程都依照這份文件執行。任何人(或任何 session)要手動調整 skill 結構前,應先讀過這份文件。

## 為什麼要分三層

Claude Code 平台對 skill 資料夾裡的內容,只有兩種真正的「自動行為」:

1. **frontmatter(`name` + `description`)永遠會被載入**到每次對話的 context(用來判斷要不要觸發這個 skill)。
2. **`SKILL.md` 本文只有在被觸發時才會載入**,而本文裡若指示 Claude 去讀 `references/`、執行 `scripts/`、使用 `assets/`,這些才會被用到。

除此之外,平台**不會**自動做任何事——不會自動讀取 skill 資料夾裡的 `CLAUDE.md`(平台只認 cwd 與其父層目錄的 `CLAUDE.md`,以及 user-level `~/.claude/CLAUDE.md`),也不會自動把某個資料夾當成「這個 skill 的記憶」或「這個 skill 的輸入/輸出」。

> 每個 skill 是這個 repo **根目錄下**的一個資料夾(例如 `skill-creator/`、`fin-agent/`),不需要額外的容器資料夾包著。下面的樹狀圖都以 `<name>/` 代表「這個 skill 自己的資料夾」。

因此,把「平台真的會用到的東西」跟「人類開發過程中用到的東西」混在同一層,會導致:
- 分不清楚這個 skill 執行時到底依賴哪些檔案
- 資料夾肥大、難以維護
- 誤以為某個資料夾存在就會自動生效(其實要靠 SKILL.md 本文明確指示)

所以採用三層式結構。

## Tier 1 — 正式內容(平台會讀取 / SKILL.md 本文會主動引用)

```
<name>/
├── SKILL.md        # 必要。frontmatter(name, description)+ 本文(行為指示)
├── references/     # 固定建立。給 Claude 查閱的知識性文件(範本、規範、golden 參考等),即使暫時是空的
├── scripts/         # 固定建立。SKILL.md 本文會指示執行的可執行腳本,即使暫時是空的
└── assets/          # 選用。會被用在輸出產物裡的靜態素材(範本檔、圖片、字型等)
```

- `references/`、`scripts/` 是 baseline,每個 skill 固定建立,不要因為暫時沒內容就省略——這是使用者明確要求的最低基準。只有 `assets/` 真的需要時才建立,不要建空殼。
- `references/`、`scripts/`、`assets/` 的命名統一用複數,跟目前已安裝的官方 skill(如 `pdf`、`deep-research`)的慣例一致。

## Tier 2 — 自管狀態(by convention,非平台機制)

```
<name>/
└── STATE.md         # 固定建立。這個 skill 自己管理的持久狀態
```

- **固定建立**,即使該 skill 目前不需要跨次對話保留狀態。
- **必須**在 `SKILL.md` 本文裡明確寫清楚「什麼時候要讀 `STATE.md`、什麼時候要寫回去」——沒有這段指示,`STATE.md` 就只是一份永遠不會被讀寫的死文件。如果目前真的沒有跨對話狀態的需求,本文至少要寫一句「目前未使用,保留給未來需要時使用」,不要留空白(這樣 `validate_skill.ps1` 的死文件檢查也不會誤判)。
- 不要取名 `CLAUDE.md` 或 `memory.md`:這兩個名字會讓人誤以為是平台自動載入的機制,實際上不是,容易誤導未來維護者。
- 內容要保持精簡,定期讓 skill 自己的邏輯裁剪過時內容,避免無限成長。

### 選用:`KB/`(累積型知識庫)

```
<name>/
└── KB/              # 選用。隨使用持續累積的知識內容
```

- 固定的規範、範本放 `references/`;會持續增加或從外部匯入的知識才放 `KB/`。
- 必須有 `KB/README.md` 寫明讀寫規則,`SKILL.md` 本文要指示何時讀、何時寫。
- 哪些內容進 git 由該 skill 決定並寫進專案 `.gitignore`;敏感個人資料處理原則同樣適用。
- `init_skill.ps1` 不會建立它。

## Tier 3 — 開發期鷹架(`.dev/`,跟 Tier 1/2 明確分層)

```
<name>/.dev/
├── plan/
│   ├── decision-log.md   # 開發決策紀錄(ADR 風格)——記錄「為什麼這樣做」
│   └── handoff.md        # 交接摘要——記錄「現在狀態、接下來該做什麼」,給下一個接手的 session/人看
├── env/
│   ├── .env.example      # 可 commit 的範本(假值/空白)
│   └── .env              # 實際敏感值 → 必須 gitignore
├── tests/
│   ├── input/            # 開發期測試固件的輸入
│   └── output/           # 對應的 golden 輸出,用於比對驗證
└── tmp/
    └── .gitkeep          # 暫存/執行副檔案 → 必須 gitignore(除 .gitkeep)
```

- `.dev/` 底下的東西**不是** Claude Code 平台會自動讀取的內容,`SKILL.md` 本文**不應該**依賴 `.dev/` 裡的檔案才能正常執行——如果本文需要引用某份資料才能運作,那份資料應該在 Tier 1 的 `references/`、`assets/`,不是 `.dev/`。
- `.dev/plan/`、`.dev/env/`、`.dev/tests/`、`.dev/tmp/` 全部固定建立(開發過程幾乎都會用到,`.dev/env/` 至少先有 `.env.example` 佔位,等真的需要金鑰時再補實際變數)。
- **`decision-log.md` 跟 `handoff.md` 的分工**:`decision-log.md` 是歷史記錄,只會累加,記錄每次重要決策的時間點與理由,不需要每次對話都更新;`handoff.md` 是「目前狀態」的快照,每次有進度就要**覆寫更新**(不是累加),確保任何時候接手的人/session 讀這一份就能知道現狀、未決項目、建議的下一步,不用翻完整個對話紀錄或 decision-log 才能拼湊出來。如果這個 skill 的工作需要跨 session 交接(例如使用者說「換個 session 繼續」),在交接前務必先把 `handoff.md` 更新成最新狀態。
- **`input/`、`output/` 的定位**:這是「開發期用來驗證 scripts 行為是否正確」的測試固件,**不是** skill 執行時的正式輸入/輸出管道。Claude Code 的 skill 是靠觸發詞 + SKILL.md 指示被喚起,不是函式呼叫,沒有「自動從某個資料夾讀輸入、自動寫到某個資料夾」這種機制——這一切都要靠 SKILL.md 本文裡寫的指令實現。
- **`tmp/` 的定位**:這個 session 環境本身會提供一個專屬的 scratchpad 目錄,用於單次對話中的臨時檔案,那是**優先**選項。`.dev/tmp/` 只用在「這個暫存檔案跟該 skill 的邏輯緊密綁定,需要保留在固定的相對路徑才能讓 scripts 正常運作(例如腳本預期在固定路徑讀寫中繼檔)」的情境,且必須嚴格 gitignore。

## `.gitignore` 規則(專案根目錄,所有 skill 共用)

```
*/.dev/env/.env
*/.dev/tmp/*
!*/.dev/tmp/.gitkeep
```

`.dev/plan/`、`.dev/tests/` 底下的內容**要 commit**(它們記錄了開發脈絡與回歸測試基準,對未來維護有價值);只有 `.dev/env/.env`(真實敏感值)與 `.dev/tmp/` 的內容(純暫存)要排除。

## 敏感個人資料處理原則(適用所有 skill,不限特定領域)

任何 skill——不只理財相關,也包含健康紀錄、密碼管理、聯絡人資料等——只要設計上會接觸使用者的**真實敏感個人資料**,都要遵守以下底線:

1. **真實敏感資料不進這個 repo 的任何路徑**,包含 `.dev/` 之下的任何位置,即使有 gitignore 保護。理由:gitignore 只防「忘記加規則」,防不住誤用 `git add -f`、規則寫錯、或其他同步/備份工具誤觸碰。
2. **真實資料放在 repo 之外**,由使用者在對話中明確提供/指定檔案路徑;skill 的 scripts 只處理「當下使用者指定的路徑」,不預設、不假設、不建立任何站內固定的資料存放資料夾。
3. **`.dev/env/` 只存放金鑰/憑證,不是存放使用者實際敏感資料的地方**——兩者是不同類別,不要混用。例如:串接某個 API 需要的 token 放 `.dev/env/`;使用者的真實帳戶餘額、病歷、密碼明細則完全不該出現在這個 repo 裡。
4. 若這個 repo 曾經或即將跟任何真實敏感資料共存(例如某個 skill 執行時暫時讀取過使用者指定的真實資料檔案),**每次 commit/push 前都要人工檢查 `git status`/`git diff`**,不能只靠 gitignore 自動防護——尤其當這個 repo 已經連接 git remote 時。
5. 測試固件(`.dev/tests/{input,output}`)一律使用假資料/合成資料,禁止放真實敏感數字。

個別領域(例如理財)可以在自己的 `references/` 裡針對這份原則做延伸(例如具體的資料存放路徑慣例、領域專屬的分類法),但不應該重新定義或放寬這份底線。

## SKILL.md frontmatter 撰寫檢查清單

- `name`:kebab-case,跟資料夾名稱一致。
- `description`:
  - 明確寫出 **TRIGGER**(什麼關鍵字/情境該喚起這個 skill)
  - 明確寫出 **SKIP**(哪些情境不該誤觸發,尤其是跟其他已安裝 skill 重疊的情境)
  - 保持精簡——這段文字每次對話都會被載入到 context

## 新 skill 的 Create 檢查清單

1. 名稱是否已存在衝突(根目錄下的 `<name>/` 不能已存在)。
2. Tier 1 的 `references/`、`scripts/` 是否固定建立(即使暫時是空的);`assets/` 是否只在真的需要時才建。
3. `STATE.md` 是否固定建立,`SKILL.md` 本文是否有對應的讀寫指示(或至少一句「目前未使用」的承認)。
4. `.dev/` 是否完整(plan/{decision-log.md, handoff.md}、env/{.env.example}、tests/、tmp/ 全部固定建立)。
5. 專案根目錄 `.gitignore` 是否涵蓋這個 skill 的 `.dev/env/.env` 與 `.dev/tmp/`。
6. `README.md` 的 skill 索引是否同步更新。
