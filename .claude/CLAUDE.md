# Claude_code skills 專案

這個 repo 用來開發、測試、版本管理自製的 Claude Code skills。

## 慣例

- 新增或修改 skill 一律透過呼叫 `skill-creator` 這個 skill 完成,不要手動建立資料夾/檔案,確保每個 skill 的目錄結構與規範一致。
- `skill-creator` 內的 `references/skill-structure-guide.md` 是 skill 目錄結構的權威規範文件(三層式:正式內容 / 自管狀態 / 開發期鷹架 `.dev/`)。
- 回覆一律使用繁體中文(台灣)

## 多 session 共用工作目錄

這個目錄可能同時有多個 session 在改。

- 改任何既有的共用檔案前,先執行 `git status` 並重讀該檔案。
- 共用檔案只用 Edit/Write 改,不用 `>>`、`sed -i` 等 shell 指令寫入(hook 檢查不到)。
- commit 時逐一指定檔案;禁用 `git add -A`、`git add .`、`git add -u`、`git commit -a`。
- 改 `fin-agent/scripts/fetch_page.py` 後執行 `fin-agent/.dev/tests/test_fetch_page.py`,並確認依賴它的 skill。
- 上述部分由 `.claude/hooks/shared_repo_guard.py` 強制;被擋時照訊息處理,不繞過。
