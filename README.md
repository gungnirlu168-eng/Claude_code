# Claude_code

自製 Claude Code skills 的開發專案。

## 結構

```
.claude/
  CLAUDE.md          # 給 Claude Code 讀的專案說明與慣例
  settings.json      # 專案層級設定(共用,會 commit)
<skill-name>/        # 每個 skill 直接放在根目錄下,不另外包一層容器資料夾
  SKILL.md           # 必要:frontmatter(name, description)+ 本文
  references/        # 選用:給 Claude 查閱的知識性文件
  scripts/           # 選用:本文會指示執行的腳本
  assets/            # 選用:輸出產物會用到的靜態素材
  STATE.md           # 選用:skill 自管的持久狀態(需在本文寫明讀寫時機)
  .dev/              # 開發期鷹架,跟上述正式內容分層
    plan/{decision-log.md, handoff.md}
    env/.env.example   # .env 本身 gitignore
    tests/{input,output}/
    tmp/               # gitignore
```

新增/修改 skill 一律透過呼叫 `skill-creator`(見 `skill-creator/`)完成,確保結構一致。完整規範見 `skill-creator/references/skill-structure-guide.md`。

## 目前的 skill

| skill | 說明 |
|---|---|
| [skill-creator](skill-creator/SKILL.md) | 建立/更新/驗證/退役其他 skill 的骨架與目錄結構 |
| [fin-agent](fin-agent/SKILL.md) | 個人理財 skill 家族入口;受限抓網頁腳本 |
| [fin-baban-sell](fin-baban-sell/SKILL.md) | 巴班同學賣股:查指定週次賣出的台/美/日股標的 |
