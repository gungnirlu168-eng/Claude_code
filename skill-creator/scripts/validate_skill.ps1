<#
檢查一個 skill 資料夾是否符合三層式規範。

用法:
    powershell -File scripts/validate_skill.ps1 -Path <skill 資料夾路徑,如 fin-agent>

詳見 skill-creator/references/skill-structure-guide.md
#>
param(
    [Parameter(Mandatory = $true)][string]$Path
)

$ErrorActionPreference = "Stop"

$SkillDir = (Resolve-Path $Path).Path
$SkillMdPath = Join-Path $SkillDir "SKILL.md"

$script:results = @()
function Report {
    param([string]$Level, [string]$Message)
    $script:results += [pscustomobject]@{ Level = $Level; Message = $Message }
}

if (-not (Test-Path $SkillMdPath)) {
    Report "FAIL" "SKILL.md 不存在"
}
else {
    $text = Get-Content -Raw -Encoding UTF8 $SkillMdPath

    $name = ""
    $description = ""
    $body = $text

    if ($text -match '(?s)^---\r?\n(.*?)\r?\n---\r?\n(.*)$') {
        $rawFrontmatter = $Matches[1]
        $body = $Matches[2]
        foreach ($line in ($rawFrontmatter -split '\r?\n')) {
            if ($line -match '^([^:]+):\s*(.*)$') {
                $key = $Matches[1].Trim()
                $value = $Matches[2].Trim().Trim('"')
                if ($key -eq "name") { $name = $value }
                if ($key -eq "description") { $description = $value }
            }
        }
    }
    else {
        Report "FAIL" "SKILL.md 缺少 YAML frontmatter(--- ... ---)"
    }

    $folderName = Split-Path -Leaf $SkillDir

    if (-not $name) {
        Report "FAIL" "frontmatter 缺少 name"
    }
    elseif ($name -ne $folderName) {
        Report "WARN" "frontmatter 的 name($name)跟資料夾名稱($folderName)不一致"
    }

    if (-not $description) {
        Report "FAIL" "frontmatter 缺少 description"
    }
    else {
        if ($description.Length -gt 600) {
            Report "WARN" "description 偏長($($description.Length) 字),每次對話都會載入,建議精簡"
        }
        $lowered = $description.ToLower()
        if (($lowered -notmatch 'trigger') -and ($description -notmatch '觸發') -and ($description -notmatch '情境')) {
            Report "WARN" "description 看不出明確的 TRIGGER 情境,建議補充什麼關鍵字/情境該喚起這個 skill"
        }
        if (($lowered -notmatch 'skip') -and ($description -notmatch '不要用於') -and ($description -notmatch '排除')) {
            Report "WARN" "description 看不出明確的 SKIP/排除情境,建議補充避免跟其他 skill 誤觸發重疊"
        }
    }

    $devDir = Join-Path $SkillDir ".dev"
    if (Test-Path $devDir) {
        $devRefs = [regex]::Matches($body, '\.dev/[\w./-]+') | ForEach-Object { $_.Value } | Sort-Object -Unique
        if ($devRefs) {
            $refList = $devRefs -join ', '
            Report "WARN" "SKILL.md 本文提到 .dev/ 路徑($refList)——若只是說明規範(如 skill-creator 本身)可忽略;若是要求 Claude 讀取該路徑才能正常執行,應改放進 Tier 1(references/scripts/assets)"
        }
    }

    $stateMdPath = Join-Path $SkillDir "STATE.md"
    if ((Test-Path $stateMdPath) -and ($body -notmatch 'STATE\.md')) {
        Report "WARN" "STATE.md 存在,但 SKILL.md 本文沒有提到它——STATE.md 可能是死文件(平台不會自動讀寫它)"
    }

    $projectRoot = Split-Path -Parent $SkillDir   # skill 資料夾直接放在 repo root 下,上一層就是 root
    $gitignorePath = Join-Path $projectRoot ".gitignore"
    $gitignoreText = ""
    if (Test-Path $gitignorePath) {
        $gitignoreText = Get-Content -Raw $gitignorePath
    }

    $envDir = Join-Path $devDir "env"
    if ((Test-Path $envDir) -and ($gitignoreText -notmatch [regex]::Escape(".dev/env/.env"))) {
        Report "FAIL" "存在 .dev/env/ 但專案 .gitignore 沒有排除 .dev/env/.env,有洩漏敏感資訊風險"
    }
    $tmpDir = Join-Path $devDir "tmp"
    if ((Test-Path $tmpDir) -and ($gitignoreText -notmatch [regex]::Escape(".dev/tmp"))) {
        Report "WARN" "存在 .dev/tmp/ 但專案 .gitignore 沒有排除其內容"
    }

    # references/、scripts/ 現在是固定建立的 baseline,空著是正常狀態,不檢查;只有 assets/ 還是選用,空了才值得提醒
    $assetsDir = Join-Path $SkillDir "assets"
    if ((Test-Path $assetsDir) -and ((Get-ChildItem $assetsDir -Force | Measure-Object).Count -eq 0)) {
        Report "WARN" "assets/ 存在但是空的,建議移除空殼資料夾(assets/ 是選用項目)"
    }
}

Write-Host "驗證 $SkillDir"
if ($script:results.Count -eq 0) {
    Write-Host "  PASS: 未發現問題"
    exit 0
}

$ok = $true
foreach ($r in $script:results) {
    Write-Host "  $($r.Level): $($r.Message)"
    if ($r.Level -eq "FAIL") { $ok = $false }
}
if ($ok) { exit 0 } else { exit 1 }
