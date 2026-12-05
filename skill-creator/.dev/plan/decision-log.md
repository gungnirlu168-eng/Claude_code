# skill-creator — 開發決策紀錄

這份文件記錄 `skill-creator` 自己的設計決策(dogfooding:它遵守自己定義的規範),同時也是給未來建立新 skill 時參考的範例。

## 2026-12-05 — 初始設計

**背景**:使用者想在 `skills/<name>/` 內建立涵蓋 CLAUDE.md、memory.md、plan、env、reference、input、script、output、tmp 的骨架,交由一個 meta-skill「skill-creator」統一建立,而不是每次手動建。

**關鍵決策**:

1. **三層式分層**(Tier 1 正式內容 / Tier 2 自管狀態 / Tier 3 開發期鷹架 `.dev/`)。
   理由:Claude Code 平台只會自動載入 SKILL.md 的 frontmatter 與(觸發時)本文;本文主動引用的 `references/scripts/assets` 才會被用到。把開發過程產物(plan、測試固件、暫存)跟這些混在一起,會讓「這個 skill 執行時真正依賴什麼」變得不清楚,也會讓資料夾肥大。

2. **CLAUDE.md/memory.md → 改名 STATE.md,定位為「skill 自管狀態」**。
   理由:平台不會遞迴讀取 `skills/<name>/CLAUDE.md`(只讀 cwd 與父層目錄的 CLAUDE.md),也不會把某個資料夾當成特定 skill 的記憶。沿用 CLAUDE.md/memory.md 這兩個名字,會讓人誤以為有平台自動載入機制,實際上沒有——必須在 SKILL.md 本文明確寫讀寫時機才會生效。

3. **tmp/ 保留在 `.dev/` 內**(使用者決定,而非改用 session scratchpad)。
   理由:使用者需求是「跟特定 skill 邏輯緊密綁定、需要固定相對路徑保留」的暫存場景,跟單次對話的 scratchpad 用途不同,保留但嚴格 gitignore,並在規範文件中界定兩者分工。

4. **env 敏感資訊採 `.env.example`(commit)+ `.env`(gitignore)**。
   理由:比照專案現有 `.claude/settings.local.json` 的 gitignore 慣例,避免密鑰進版控。

5. **input/output 收斂為 `.dev/tests/{input,output}`,定位為開發期測試固件,非 runtime I/O channel**。
   理由:Claude Code 的 skill 沒有正式的函式呼叫式 I/O 介面,靠觸發詞 + SKILL.md 指令運作;套用「模組有 input/output」的思維容易誤導維護者以為資料夾存在就會自動生效。

**範圍邊界**:這次只建立 skill-creator 本身與專案骨架(`.claude/settings.json`、`.claude/CLAUDE.md`、`.gitignore`),不建立任何功能性範例 skill,也不處理使用者未來要做的「理財 agent」(留給另一個 session)。

## 2026-12-05 — 拿掉多餘的一層 `skills/`

**背景**:repo 根目錄本身就叫 `skills`,內部又建了同名的 `skills/` 子資料夾放每個 skill,變成 `.../skills/skills/skill-creator` 這種多餘雙層巢狀。使用者指出後要求精簡成一層。

> **注意**:這則條目之前(「初始設計」)寫的 `skills/<name>/`、`skills/skill-creator/` 這類路徑,都是**當時**的結構描述,已經不是現在的實際路徑——現在每個 skill 直接放在 repo 根目錄下(例如 `skill-creator/`、`fin-agent/`),不要照抄舊條目裡的路徑。

**關鍵決策**:用 `git mv` 把 `skills/skill-creator` → `skill-creator`、`skills/fin-agent` → `fin-agent`,移除空的 `skills/` 容器資料夾;同步修正 `init_skill.ps1`/`validate_skill.ps1` 的路徑推導邏輯(原本要往上兩層才到 repo root,現在只要一層),並更新所有寫死路徑字串的文件(`SKILL.md`、`skill-structure-guide.md`、`.gitignore`、`README.md`、測試固件等)。歷史 `decision-log.md` 條目的文字本身不回頭改,只在這裡加註說明。
