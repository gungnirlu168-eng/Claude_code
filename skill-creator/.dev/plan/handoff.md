# skill-creator — Handoff(交接摘要)

> 這份文件記錄「現在狀態、接下來該做什麼」,每次有重要進度就要**覆寫更新**(不是累加)。理由詳見 `decision-log.md`。

## 目前狀態

`skill-creator` 已完整建好並實測可用(PowerShell 版,不是 Python——這台機器原本沒裝 Python,後來才另外用 winget 裝了 3.12,但 `skill-creator` 的腳本沒有改回 Python,目前維持 PowerShell)。

- `SKILL.md`:Create/Update/Validate/Retire 四種模式都已定義。
- `references/skill-structure-guide.md`:三層式結構規範,已加入「敏感個人資料處理原則」通用章節(給所有 skill 用,不限理財)。
- `scripts/init_skill.ps1`、`scripts/validate_skill.ps1`:已實測通過,包含錯誤處理(重複建立、不合法名稱)、`-Update` 模式(略過已存在內容,也會跳過已有真實內容的資料夾,不會亂塞多餘 `.gitkeep`)。
- `assets/templates/`:`SKILL.md.template`、`STATE.md.template`、`plan_decision-log.md.template`、`plan_handoff.md.template`、`gitignore.template`。
- `.dev/tests/`:`input/sample-invocation.txt`、`output/expected-tree.txt`(文字描述型測試固件,不是自動化測試腳本)。
- `STATE.md`、`.dev/env/.env.example`:2026-12-05 補上,目前內容是「尚未使用」的佔位。

**2026-12-05 兩次調整**(已 commit + push,見下方 Git 狀態):
1. 拿掉多餘的一層 `skills/` 容器資料夾,每個 skill 直接在 repo 根目錄下。
2. `references/`、`scripts/`、`STATE.md`、`.dev/env/` 從「選用」改成**固定建立**(baseline),只有 `assets/` 還是選用——理由跟細節見 `decision-log.md`。

## 已拍板的決策(理由詳見 decision-log.md)

- 三層式結構(Tier 1 正式內容 / Tier 2 自管狀態 STATE.md / Tier 3 開發期鷹架 `.dev/`)。
- `.dev/tmp/` 保留在 skill 目錄內(使用者選擇,不改用 session scratchpad),但嚴格 gitignore。
- `decision-log.md`(記「為什麼」)與 `handoff.md`(記「現狀與下一步」)分工,兩者都固定建立。
- baseline(`references/`、`scripts/`、`STATE.md`、`.dev/env/`)一律固定建立,不視需要;只有 `assets/` 選用。

## 待決/未決項目

- 目前沒有自動化測試(例如 pytest/Pester),`.dev/tests/` 只是文字描述型固件,靠人工或 Claude 手動跑 `init_skill.ps1` 驗證。
- Python 已裝好(3.12.10),但目前沒有計畫把腳本改回 Python——除非使用者之後明確要求。

## 建議的下一步

目前沒有進行中的工作。若要新增功能(例如改進 `validate_skill.ps1` 的 description 檢查邏輯,目前是粗略的關鍵字比對,可能有誤判),先更新這份 handoff.md 再開始。

## Git 狀態

- commit `b683cf6`(建立 skill-creator/fin-agent 骨架)、`a86abf0`(拿掉多餘的 `skills/` 層)都已 push 到 `origin/main`。
- 這次「baseline 固定建立」的調整(`init_skill.ps1`/`validate_skill.ps1`/`SKILL.md`/`skill-structure-guide.md` 的修改,加上補齊 `fin-agent`/`skill-creator` 自己的 `STATE.md`/`scripts/`/`.dev/env/`)**截至這份文件寫入時還沒 commit**。接手者應先確認 `git status`。
