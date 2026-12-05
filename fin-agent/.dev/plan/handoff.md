# fin-agent — Handoff(交接摘要)

> 這份文件記錄「現在狀態、接下來該做什麼」,每次有重要進度就要**覆寫更新**(不是累加)。理由詳見 `decision-log.md`。

## 目前狀態

- `fin-agent` 是個人理財 skill 家族的**入口/總覽**,本身不做財務計算。
- 家族成員:`fin-baban-sell`(2026-12-06 建立)。`fetch_page.py` 另提供它使用的 `Session`(GET + 僅限分頁按鈕的 POST)。原始查詢的後續狀態見該 skill 的 handoff。
- 已有 `scripts/fetch_page.py`(受限抓網頁:GET、https、白名單僅 `stocks.ddns.net`、拒絕 query/fragment、解析到非公網 IP 即中止、轉址逐跳檢查)。
- `SKILL.md` 已寫入抓網頁規則;專案 `.claude/settings.json` 已加對應 allow。
- `STATE.md` 目前未使用。

## 知識庫(2026-12-06)

- 目的:讓 skill 判斷標的股價貴或便宜。`KB/` 內容 gitignore,只有規則與範本進 git。
- 21 講全文已匯入(6 個分頁、147 則版主貼文、390 張圖,下載失敗 0)。
- 圖片在 `.dev/tmp/lecture-images/`(約 67 MB,暫存)。已轉寫 57 張(第 13 講全部、第 4–7 講命中估值詞者);**剩 333 張未轉**,講稿內沒有「圖中內容」區塊的就是未轉。
- 刪圖條件:390 張全部轉寫、使用者抽查、列清單經確認後才刪。空的 `KB/lectures/images/`(只剩 `.gitkeep`)是否移除:待使用者決定。
- 算法:`KB/valuation/method.md`;驗算:`KB/valuation/validation/lecture_examples.md`。

### 下一步

1. 寫淑價/貴價計算腳本:需使用者指定財報網站與市場。
2. 確認 method.md 的待驗證項:IRR/PER 換軌條件、PER 法的 EPS 口徑、預期常利 0.9/0.1。
3. 目前的盈再表淑貴價:使用者登入 Watchlist 後另存到 repo 外新資料夾,再寫解析腳本(只輸出代號、淑價、貴價、日期;不碰帳密或 cookie)。

## 防衝突機制(2026-12-06)

- `.claude/hooks/shared_repo_guard.py` 已註冊並實測會擋 `git add -A`;規則見 `.claude/CLAUDE.md`。
- 測試:`.claude/hooks/test_shared_repo_guard.py`、`fin-agent/.dev/tests/test_fetch_page.py`。
- 限制:用 shell 指令直接寫檔不受雜湊檢查。

## 驗證結果(2026-12-05)

- 抓首頁成功;其他網域、http、query、非 443 port、userinfo 皆被拒絕。
- 轉址阻擋與私有 IP 阻擋:直接呼叫函式、替換 DNS 解析驗證(未對真實轉址伺服器測)。
- `validate_skill.ps1` **未執行**:被 PowerShell 執行原則擋下。已讀腳本人工核對各檢查項,未發現問題。
- allow 規則是否讓抓取「不跳詢問」:待使用者確認。

## 待決/未決項目

- 已放寬 query:只接受一個 `user=<8 位作者>` 或 `goto=<數字>`(離線接受/拒絕案例全過)。
- 討論串翻頁是 POST,但首頁列表的 `?goto=<回覆 id>` 連結可 GET 到該回覆所在頁(實測 pinkdavid 串到最後一頁)。`?user=` 從最舊的第 1 頁開始,查近期貼文沒用。
- 原始查詢(WK2649~2650)已由 `fin-baban-sell` 跑過 WK2649。
- 既有 allow `Bash(python *)` 範圍很寬,是否收窄未決定。
- 真實財務資料的 repo 外存放路徑仍未定(見 `references/financial-data-policy.md`)。

## 環境注意

- PATH 上的 `python` 是 Windows Store 假殼(exit 49);用 `C:/Users/PXYAH/AppData/Local/Programs/Python/Python312/python.exe`。

## Git 狀態

- 2026-12-06 備份 commit(是否已 push 以 `git status` 為準)。
- 刻意未納入版控:`fin-baban-sell/references/aliases.tsv`(名單可能反映持股)、`fin-baban-sell/.dev/env/.env.example`(內容未確認)。兩者是否納入待使用者決定。
