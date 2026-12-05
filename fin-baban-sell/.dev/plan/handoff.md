# fin-baban-sell — Handoff(交接摘要)

> 這份文件記錄「現在狀態、接下來該做什麼」,每次有重要進度就要**覆寫更新**(不是累加)。

## 目前狀態

- `SKILL.md`、`scripts/collect_posts.py` 可用。`STATE.md`、`references/` 未使用。
- 2026-12-06 實跑 `--wk 2649-2650`:20 個主題、27 次請求、82 則貼文、腳本回報缺漏 0。WK2650 尚未開始,WK2649 當時尚未結束。
- 離線測試 `.dev/tmp/test_collect.py` 全過。`.dev/tmp/` 被 gitignore,不進版控。

- `scripts/compare_holdings.py` + `references/aliases.tsv`:2026-12-06 以 WK2648-2649 比對成功;合成資料測試 `.dev/tmp/test_compare.py` 全過。賣股清單 tsv 目前由一次性腳本 `.dev/tmp/build_sells.py` 產生(貼文編號寫死)。
- 持股檔目前在 `fin-agent/input/`(repo 內,已加 gitignore)。這違反財務資料規範「真實資料放 repo 外」,是否搬出待使用者決定。

## 已知限制

- 不讀圖片;多位作者的部分賣出明細只在圖片裡。
- 以主題「最後回覆時間」決定要查哪些主題;只掃首頁的主題清單。
- 同一主題往前翻頁假設貼文依時間排序。
- 市場分類與去重由 Claude 判讀;`.dev/tmp/us_tickers.py` 是一次性輔助(貼文編號寫死),尚未整合。

## 建議的下一步

- WK2650 結束後重跑。
- 需要圖片明細時,先跟使用者確認圖片網域與讀取方式。

## Git 狀態

- 尚未 commit。
