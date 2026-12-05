# fin-agent — Handoff(交接摘要)

> 這份文件記錄「現在狀態、接下來該做什麼」,每次有重要進度就要**覆寫更新**(不是累加)。理由詳見 `decision-log.md`。

## 目前狀態

- `fin-agent` 只是個人理財 skill 家族的**入口/總覽骨架**,本身不做任何實際財務計算。
- 家族目前**沒有任何** `fin-<capability>` 子 skill(記帳、預算、投資、稅務都還沒建)。
- 已有實質內容的檔案:
  - `SKILL.md`:TRIGGER/SKIP 與本文已寫好,誠實標註家族是空的。
  - `references/financial-data-policy.md`:財務領域的資料處理規範已寫好。
  - `.dev/plan/decision-log.md`:已補上這次的決策紀錄。
- 仍是模板佔位(.gitkeep)、沒有實質內容:`.dev/tests/input/`、`.dev/tests/output/`、`.dev/tmp/`。

## 已拍板的決策(理由詳見 decision-log.md)

1. 架構:skill 家族,不建 subagent。
2. 功能範疇:使用者會逐步補充需求,目前刻意不預先定義。
3. 敏感資料底線:已提升為 `skill-creator` 的通用規範,`fin-agent` 只做財務領域延伸。

## 待決/未決項目

- **真實財務資料要放在 repo 外的哪個具體路徑?** 還沒問過使用者,`financial-data-policy.md` 裡已明確標註這是待決項目。等第一個真的要處理真實資料的 `fin-<capability>` skill 要建立時,**必須先跟使用者確認這個路徑**,不要自己假設。
- 幣別格式、收支分類法等財務領域共用慣例,目前只留框架,還沒有實質內容。

## 建議的下一步

1. 跟使用者確認第一個要做的具體理財功能是什麼(記帳?預算?投資?稅務?)。
2. 用 `powershell -File skills/skill-creator/scripts/init_skill.ps1 -Name fin-<capability> [flags]` 建立對應子 skill。
3. 建立該子 skill 前,先讀過本 skill 的 `references/financial-data-policy.md` 與 `skill-creator` 的「敏感個人資料處理原則」。
4. 若該子 skill 會碰到真實資料,跟使用者確認具體存放路徑,並回來更新 `financial-data-policy.md` 的待決項目。
5. 新子 skill 建好後,回來更新 `../SKILL.md` 的「家族成員清單」。

## Git 狀態

截至這份文件寫入時,以下檔案**尚未 commit**(仍是 untracked/modified,`git status` 可確認):
- `skills/fin-agent/`(整個,新增)
- `skills/skill-creator/`(整個,新增,含這次新加的 handoff.md 機制)
- `.claude/CLAUDE.md`、`.gitignore`、`README.md`(修改)
- `.claude/settings.json`(新增,內容已包含權限設定,非本次工作異動)

接手者應先確認 `git status` 是否跟上述一致,再決定是否要先 commit 才繼續開發。
