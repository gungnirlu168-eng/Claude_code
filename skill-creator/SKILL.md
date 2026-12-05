---
name: skill-creator
description: 用來在這個 repo 裡建立、修改、檢查或退役一個 Claude Code skill 的骨架與目錄結構(三層式:正式內容 SKILL.md/references/scripts/assets、自管狀態 STATE.md、開發期鷹架 .dev/)。觸發情境:使用者說「幫我建立一個新 skill」「幫這個 skill 補上 scripts」「檢查這個 skill 符不符合規範」「這個 skill 不要了/退役」,或任何要在這個 repo 的根目錄下新增/調整 skill 資料夾結構的需求。不要用於:實際撰寫某個 skill 的業務邏輯內容(那是 SKILL.md 本文該做的事,skill-creator 只負責骨架與結構,不負責幫你想這個 skill 要怎麼解決問題);不要用於跟 skill 目錄結構無關的一般程式開發任務。
---

# skill-creator

這個 skill 負責在這個 repo 的根目錄下建立、更新、驗證、退役其他 skill 的骨架(每個 skill 是根目錄下的一個 `<skill-name>/` 資料夾),確保整個 repo 的 skill 結構一致。完整規範請見 [references/skill-structure-guide.md](references/skill-structure-guide.md)——執行任何動作前先讀過這份文件。

## 核心原則(務必記住)

1. **三層式結構**,不要把三層混在一起:
   - **Tier 1(正式內容)**:`SKILL.md`(必要)、`references/`、`scripts/`(固定建立,即使暫時是空的)、`assets/`(唯一還選用的項目,依需求才建)。這是 Claude Code 平台會讀取/skill 本文會主動引用的內容。
   - **Tier 2(自管狀態)**:`STATE.md`(固定建立)。平台**不會**自動載入這個檔案——它只是一份普通檔案,必須在該 skill 的 SKILL.md 本文裡明確寫「什麼時候要讀它、什麼時候要寫回它」,否則它就是死文件;如果暫時沒有跨對話狀態的需求,本文至少要寫一句「目前未使用,保留給未來需要時使用」,不要留空白。
   - **Tier 3(開發期鷹架)**:`.dev/`,內含 `plan/`(開發規劃/決策紀錄)、`env/`(固定建立,至少有 `.env.example` 可 commit,`.env` 實際敏感值要 gitignore)、`tests/{input,output}`(開發期測試固件,不是 skill 執行時的 I/O channel)、`tmp/`(跟該 skill 邏輯緊密綁定、需要固定相對路徑保留的暫存;純粹臨時性暫存還是建議用 session 的 scratchpad,不要濫用這裡)。
2. **baseline 固定建立,只有 `assets/` 選用**:`SKILL.md`、`STATE.md`、`references/`、`scripts/`、`.dev/{plan,env,tests,tmp}` 每次都固定建立,即使暫時是空的——這是使用者明確要求的最低基準,不要因為「避免空殼資料夾」自作主張省略。`assets/` 不在這個基準清單裡,只有實際需要素材檔案時才建立。
3. **絕不覆寫既有內容**:建立前一定先確認根目錄下的 `<name>/` 是否已存在。

## 模式判斷

根據使用者的意圖,判斷進入哪個模式:

| 使用者意圖 | 模式 |
|---|---|
| 要建立一個全新的 skill | **Create** |
| 目標 skill 已存在,要補內容或調整 | **Update** |
| 要檢查某個 skill 是否符合規範 | **Validate** |
| 某個 skill 不再需要了 | **Retire** |

## Create 模式

1. 確認 skill 名稱是 kebab-case(全小寫、用 `-` 連接)。
2. 檢查根目錄下的 `<name>/` 是否已存在——若存在,改走 **Update** 模式,並告知使用者。
3. 跟使用者確認(或依對話上下文合理判斷)這個新 skill 是否需要 `assets/`(唯一還選用的項目;`references/`、`scripts/`、`STATE.md`、`.dev/env/` 一律固定建立,不用問)。
4. 執行 `powershell -File skill-creator/scripts/init_skill.ps1 -Name <name> [-WithAssets]` 產生骨架。這個腳本會:
   - 套用 `assets/templates/` 下的範本,代換 `{{skill_name}}` 等變數
   - 固定建立 `SKILL.md`、`STATE.md`(含讀寫指令段落的 TODO)、`references/.gitkeep`、`scripts/.gitkeep`、`.dev/plan/{decision-log.md, handoff.md}`、`.dev/env/.env.example`、`.dev/tests/{input,output}/`、`.dev/tmp/.gitkeep`
   - 冪等地把 `.gitignore` 規則(`*/.dev/env/.env`、`*/.dev/tmp/*`)寫入專案根目錄 `.gitignore`(若已存在規則則不重複寫入)
5. 提示使用者填寫 `SKILL.md` frontmatter 的 `description`,依照以下檢查清單:
   - **TRIGGER**:明確寫出什麼關鍵字/情境應該喚起這個 skill
   - **SKIP**:明確寫出哪些情境不該誤觸發,避免跟其他已安裝 skill 重疊(可參考目前已安裝 skill 的 description 風格)
   - **精簡**:description 每次對話都會被載入到 context,避免冗長
6. 完成後執行 `powershell -File skill-creator/scripts/validate_skill.ps1 -Path <name>` 驗證。
7. 提醒使用者同步更新專案根目錄 `README.md` 的 skill 清單。

## Update 模式

- 只新增缺少的子目錄/檔案(可重新執行 `init_skill.ps1 -Name <name> -Update [flags]`,腳本會跳過已存在的檔案)。
- 若目標檔案已存在且有實際內容,**先詢問使用者是否要覆寫**,不要自動覆寫。

## Validate 模式

執行 `powershell -File skill-creator/scripts/validate_skill.ps1 -Path <name>`,檢查:
- `SKILL.md` frontmatter 是否完整(`name`、`description` 存在;`description` 長度與是否包含明確觸發/排除情境)
- 三層式分層是否正確(SKILL.md 本文是否誤把 `.dev/` 底下的開發期檔案當成執行時必要依賴)
- 若存在 `STATE.md`,SKILL.md 本文是否有提到如何讀寫它(避免死文件)
- `.gitignore` 是否涵蓋該 skill 的 `.dev/env/.env` 與 `.dev/tmp/`

把腳本的 PASS/WARN/FAIL 結果整理成人話回報給使用者,並針對 FAIL/WARN 項目提出具體修正建議。

## Retire 模式

1. 詢問使用者是要**刪除**還是**歸檔**(移到根目錄下的 `.trash/<name>/`,或在 `SKILL.md` frontmatter 的 description 開頭加 `[DEPRECATED]`)。
2. 更新 `README.md`,移除或標記該 skill 的索引項目。

## 參考資料

- [references/skill-structure-guide.md](references/skill-structure-guide.md) — 完整規範文件,任何不確定的細節都先查這份文件

## 自管狀態

- `STATE.md`:目前未使用,保留給未來需要跨對話狀態時使用(例如記住上次 Validate 發現但還沒修的項目)。
