# fin-agent — 開發決策紀錄

這份文件記錄這個 skill 的開發過程中做的決策與理由(ADR 風格),方便未來修改時理解脈絡。屬於 `.dev/`(開發期鷹架),會 commit,但不是 Claude Code 平台會讀取/skill 本文會依賴的內容。

## 2026-12-05 — 初始建立(骨架)

- 建立者:`skill-creator`(Create 模式,`-WithReferences`)
- 目的:使用者要開始建立先前提過的「理財 agent」,這次只建骨架,不寫實際財務邏輯。
- 關鍵決策:
  1. **架構採 skill 家族,不建 subagent**:沒有 `.claude/agents/fin-agent.md`;`fin-agent` 是家族的協調/總覽 skill,未來具體功能以 `fin-<capability>` 命名建成平行的 sibling skill(因為 Claude Code 的 skill 之間沒有真正的父子巢狀機制)。
  2. **功能範疇故意不預先定義**:記帳/預算/投資/稅務等具體功能由使用者之後逐步提出,再個別用 `skill-creator` 建立對應子 skill。
  3. **SKILL.md 誠實標註家族目前是空的**:避免 `fin-agent` 的 TRIGGER 設計成「會導向適合的子 skill」卻其實無路可導的假象。
  4. **敏感資料處理原則往上提升到 `skill-creator`**:「真實敏感資料不進 repo」這條底線不是理財專屬的,已寫進 `skill-creator/references/skill-structure-guide.md`;`fin-agent/references/financial-data-policy.md` 只做財務領域延伸、引用該通用原則。
  5. **真實資料的具體存放路徑刻意留白(待決)**:還沒跟使用者確認要放哪個 repo 外路徑,留給第一個真的要處理真實資料的 `fin-<capability>` skill 建立時再決定。

## 2026-12-05 — 補 handoff.md 機制

- 背景:使用者問「可以讓別的 session 接手嗎?有沒有 handoff.md?」,發現原本只有 decision-log.md(記「為什麼」),沒有專門給下一個 session 看「現在狀態、接下來做什麼」的文件。
- 決策:把 `handoff.md` 正式納入 `skill-creator` 的 `.dev/plan/` 範本與規範(見 `skill-structure-guide.md`),所有 skill 都固定產生這個檔案,不只 `fin-agent` 一次性處理。

## 2026-12-05 — 路徑扁平化

**背景**:repo 根目錄本身就叫 `skills`,原本每個 skill 又放在裡面多一層同名的 `skills/` 子資料夾(`skills/fin-agent/`),使用者要求拿掉這層多餘巢狀。

> **注意**:上面條目裡提到的 `skills/<name>` 路徑都是當時的描述,現在 `fin-agent` 已經直接在 repo 根目錄下,不是 `skills/fin-agent/`。

**決策**:用 `git mv skills/fin-agent fin-agent` 搬移,`SKILL.md`、`references/financial-data-policy.md`、`handoff.md` 裡寫死的路徑字串都同步更新(詳細清單見 `skill-creator` 的 decision-log 對應條目)。

## 2026-12-05 — 補齊缺的 baseline(STATE.md、scripts/、.dev/env/)

**背景**:最初用 `-WithReferences` 建立,只有 `references/`,缺了使用者原始 8 項清單裡的 `script`、`env`、`STATE.md`(CLAUDE.md/memory.md 對應項)。使用者看了實際內容後指出沒有按要求初始化。`skill-creator` 已改成這些項目一律固定建立(詳見 `skill-creator` 的 decision-log),這裡用 `init_skill.ps1 -Update` 回頭補齊,並在 `SKILL.md` 加上 `STATE.md`/`scripts/` 目前未使用的說明。

## 2026-12-05 — 新增受限抓網頁腳本 `scripts/fetch_page.py`

**背景**:要查論壇貼文;用 curl 每次跳詢問,且外部網頁內容有 prompt injection 風險。

**決策**:
1. 只做 GET、只允許 https、網域白名單寫死(`stocks.ddns.net`)、拒絕 query/fragment/userinfo/非 443 port、轉址逐跳重驗。
2. `stocks.ddns.net` 是 DDNS 網域,加解析後 IP 檢查(非公網位址即中止)。已知限制:不處理 DNS rebinding 空窗。
3. allow 與 SKILL.md 使用 Python312 完整路徑,因為 PATH 上的 `python` 是 Windows Store 假殼。
4. (同日,使用者同意)放寬 query:僅單一參數 `user=<寫死的 8 位作者>` 或 `goto=<1~10 位數字>`,因討論串翻頁是 POST,需靠 `goto` 取得近期貼文。

## 2026-12-06 — 新增家族知識庫 `KB/`

**背景**:使用者要讓 skill 判斷標的股價貴或便宜,依據是巴菲特班講稿,驗證基準是盈再表顯示的淑價、貴價。

**決策**:
1. `KB/` 全家族共用;只有規則、索引範本、條目範本、`.gitkeep` 進 git(repo 有 GitHub origin,講稿是他人著作)。代價是內容沒有遠端備份。
2. 寫入需使用者同意;講稿全文匯入由使用者明確要求。
3. 淑價/貴價由 skill 自行計算再與盈再表比對;財報資料來源為公開財經網站(網站待指定),本次未實作計算。
4. `fetch_page.py` 加圖片存檔(Content-Type 與檔頭都符合 png/jpg/gif);保留原有 `fetch`/`send` 介面,因 `fin-baban-sell` 依賴本腳本。
5. 登入頁(Watchlist)不處理帳密或 cookie;建議使用者自行另存頁面到 repo 外。

## 2026-12-06 — 圖片暫存、選擇性轉寫、防衝突 hook

1. 講稿圖片改放 `.dev/tmp/lecture-images/`;`SKILL.md` 不依賴它們。
2. 390 張先轉計算必需的 57 張(使用者比較工時與 token 後選定),其餘保留圖檔,日後再轉。
3. 本次編輯曾因使用過期內容弄壞 `fetch_page.py`(另一 session 同時修改),因此加 `.claude/hooks/shared_repo_guard.py` 與介面回歸測試。
