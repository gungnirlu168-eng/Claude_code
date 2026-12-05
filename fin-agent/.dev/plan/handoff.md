# fin-agent — Handoff(交接摘要)

> 這份文件記錄「現在狀態、接下來該做什麼」,每次有重要進度就要**覆寫更新**(不是累加)。理由詳見 `decision-log.md`。

## 目前狀態

- `fin-agent` 只是個人理財 skill 家族的**入口/總覽骨架**,本身不做任何實際財務計算。
- 家族目前**沒有任何** `fin-<capability>` 子 skill(記帳、預算、投資、稅務都還沒建)。
- 已有實質內容的檔案:
  - `SKILL.md`:TRIGGER/SKIP 與本文已寫好,誠實標註家族是空的,也加了 `STATE.md`/`scripts/` 目前未使用的說明。
  - `references/financial-data-policy.md`:財務領域的資料處理規範已寫好。
  - `.dev/plan/decision-log.md`:已補上決策紀錄。
- **2026-12-05 補齊**:`STATE.md`、`scripts/.gitkeep`、`.dev/env/.env.example` 這幾個一開始漏建的 baseline 項目,已用 `init_skill.ps1 -Update` 補上(原因:這些項目之前被設計成選用,使用者要求固定建立,詳見 decision-log)。
- 仍是模板佔位(`.gitkeep`/TODO)、沒有實質內容:`STATE.md`、`scripts/`、`.dev/env/.env.example`、`.dev/tests/input/`、`.dev/tests/output/`、`.dev/tmp/`。

## 已拍板的決策(理由詳見 decision-log.md)

1. 架構:skill 家族,不建 subagent。
2. 功能範疇:使用者會逐步補充需求,目前刻意不預先定義。
3. 敏感資料底線:已提升為 `skill-creator` 的通用規範,`fin-agent` 只做財務領域延伸。

## 待決/未決項目

- **真實財務資料要放在 repo 外的哪個具體路徑?** 還沒問過使用者,`financial-data-policy.md` 裡已明確標註這是待決項目。等第一個真的要處理真實資料的 `fin-<capability>` skill 要建立時,**必須先跟使用者確認這個路徑**,不要自己假設。
- 幣別格式、收支分類法等財務領域共用慣例,目前只留框架,還沒有實質內容。

## 建議的下一步

1. 跟使用者確認第一個要做的具體理財功能是什麼(記帳?預算?投資?稅務?)。
2. 用 `powershell -File skill-creator/scripts/init_skill.ps1 -Name fin-<capability> [flags]` 建立對應子 skill(skill-creator 現在直接在 repo 根目錄下,路徑不再帶 `skills/` 前綴)。
3. 建立該子 skill 前,先讀過本 skill 的 `references/financial-data-policy.md` 與 `skill-creator` 的「敏感個人資料處理原則」。
4. 若該子 skill 會碰到真實資料,跟使用者確認具體存放路徑,並回來更新 `financial-data-policy.md` 的待決項目。
5. 新子 skill 建好後,回來更新 `../SKILL.md` 的「家族成員清單」。

## Git 狀態

- commit `b683cf6`(建立骨架)、`a86abf0`(目錄扁平化)都已 push 到 `origin/main`。
- 這次補齊 `STATE.md`/`scripts/`/`.dev/env/` baseline 的調整**截至這份文件寫入時還沒 commit**。接手者應先確認 `git status`。
