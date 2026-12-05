# skill-creator — Handoff(交接摘要)

> 這份文件記錄「現在狀態、接下來該做什麼」,每次有重要進度就要**覆寫更新**(不是累加)。理由詳見 `decision-log.md`。

## 目前狀態

`skill-creator` 已完整建好並實測可用(PowerShell 版,不是 Python——這台機器原本沒裝 Python,後來才另外用 winget 裝了 3.12,但 `skill-creator` 的腳本沒有改回 Python,目前維持 PowerShell):

- `SKILL.md`:Create/Update/Validate/Retire 四種模式都已定義。
- `references/skill-structure-guide.md`:三層式結構規範,另外已加入「敏感個人資料處理原則」通用章節(給所有 skill 用,不限理財)。
- `scripts/init_skill.ps1`、`scripts/validate_skill.ps1`:已實測通過,包含錯誤處理(重複建立、不合法名稱)、`-Update` 模式(略過既有檔案)。
- `assets/templates/`:`SKILL.md.template`、`STATE.md.template`、`plan_decision-log.md.template`、`plan_handoff.md.template`、`gitignore.template`。
- `.dev/tests/`:`input/sample-invocation.txt`、`output/expected-tree.txt`(文字描述型測試固件,不是自動化測試腳本)。

## 已拍板的決策(理由詳見 decision-log.md)

- 三層式結構(Tier 1 正式內容 / Tier 2 自管狀態 STATE.md / Tier 3 開發期鷹架 `.dev/`)。
- `.dev/tmp/` 保留在 skill 目錄內(使用者選擇,不改用 session scratchpad),但嚴格 gitignore。
- `decision-log.md`(記「為什麼」)與 `handoff.md`(記「現狀與下一步」)分工,兩者都固定建立。

## 待決/未決項目

- 目前沒有自動化測試(例如 pytest/Pester),`.dev/tests/` 只是文字描述型固件,靠人工或 Claude 手動跑 `init_skill.ps1` 驗證。若未來要加自動化測試,要決定用什麼測試框架。
- Python 已裝好(3.12.10),但目前沒有計畫把腳本改回 Python——除非使用者之後明確要求。

## 建議的下一步

目前沒有進行中的工作。若要新增功能(例如改進 `validate_skill.ps1` 的 description 檢查邏輯,目前是粗略的關鍵字比對,可能有誤判),先更新這份 handoff.md 再開始。

## Git 狀態

截至這份文件寫入時,`skills/skill-creator/` 整個資料夾**尚未 commit**(untracked),跟 `skills/fin-agent/`、`.claude/CLAUDE.md`、`.gitignore`、`README.md`、`.claude/settings.json` 一起待處理。
