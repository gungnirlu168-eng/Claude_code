---
name: fin-agent
description: 個人理財 skill 家族(fin-*)的入口與總覽。觸發情境:使用者提出範疇還不確定、或概括性的個人理財需求(例如「幫我理財」「FIN_agent 現在能做什麼」「我想開始記帳/規劃預算/追蹤投資,但不知道從哪裡開始」)。不要用於:使用者的需求已經明確對應到某個已存在的 fin-<capability> 子 skill 時(例如已經有 fin-budget 且使用者明確說「幫我記帳」)——應讓那個子 skill 直接接手,不要讓 fin-agent 越權處理細節;也不要用於跟個人理財無關的一般財務/會計軟體開發任務。
---

# fin-agent

這是個人理財 skill 家族的入口與總覽,不是單一的理財工具。真正的理財功能由各個 `fin-<capability>` 子 skill(例如未來的 `fin-budget`、`fin-invest`、`fin-tax`)實作,`fin-agent` 的工作是:

1. **誠實告知目前家族成員**:目前家族是**空的**——還沒有任何 `fin-<capability>` 子 skill 存在。不要假裝已經有路由能力可以導向具體功能。
2. **引導使用者說清楚需求**:遇到概括性的理財需求時,先了解使用者具體想做什麼(記帳?預算?投資追蹤?稅務估算?其他?),再建議用 `skill-creator` 建立對應的 `fin-<capability>` 子 skill。
3. **把關敏感資料規範**:任何 `fin-*` skill(包含未來新建的)在處理真實財務資料前,必須先讀過 [references/financial-data-policy.md](references/financial-data-policy.md)。

## 家族成員清單

目前沒有任何 `fin-<capability>` 子 skill。每新增一個成員,回來更新這份清單(格式:`fin-<capability>` — 一句話說明)。

## 使用的資源

- [references/financial-data-policy.md](references/financial-data-policy.md):`fin-*` 家族的財務資料處理規範,任何子 skill 建立前都要先讀過。
- `scripts/`:目前沒有腳本,保留給未來需要共用邏輯時使用。

## 自管狀態

- `STATE.md`:目前未使用,保留給未來需要跨對話狀態時使用(例如記住使用者已表達過的理財需求,避免每次都重新問一輪)。
