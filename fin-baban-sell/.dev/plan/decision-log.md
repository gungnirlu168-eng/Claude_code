# fin-baban-sell — 開發決策紀錄

這份文件記錄這個 skill 的開發過程中做的決策與理由(ADR 風格),方便未來修改時理解脈絡。屬於 `.dev/`(開發期鷹架),會 commit,但不是 Claude Code 平台會讀取/skill 本文會依賴的內容。

## 2026-12-06 — 初始建立

- 建立者:skill-creator(Create 模式)。
- 目的:查指定週次、指定作者賣出的標的(中文名「巴班同學賣股」)。
- 關鍵決策:
  1. 翻頁只能靠 ASP.NET postback,使用者同意**只為翻頁開放 POST**:target/argument 限分頁按鈕,body 只取自剛抓到頁面的 hidden 欄位。邏輯放在 `fin-agent/scripts/fetch_page.py`,其 CLI 仍只做 GET。
  2. 腳本只負責擷取與篩選;賣出判讀與市場分類交給 Claude。
  3. 開發與測試腳本一律放 `.dev/tmp/`(使用者要求)。

## 2026-12-06 — 持股比對

- 使用者匯出收藏股 `.xlsx` 放在 `fin-agent/input/`;先加 gitignore。
- `compare_holdings.py` 只轉換代號、名稱、交易所欄,只印命中項,不寫檔。
- 台股與日股的 4 碼代號會重疊,所以台股只比台股;日股與美股互通(ADR)。
- 「只要減碼就算賣股」(使用者定義)。
