<#
依三層式規範,建立或更新一個 Claude Code skill 的骨架。
SKILL.md、STATE.md、references/、scripts/、.dev/{plan,env,tests,tmp} 一律固定建立(baseline)。
assets/ 仍是選用,帶 -WithAssets 才會建。

用法:
    powershell -File scripts/init_skill.ps1 -Name <skill-name> [-Update] [-WithAssets]

詳見 skill-creator/references/skill-structure-guide.md
#>
param(
    [Parameter(Mandatory = $true)][string]$Name,
    [switch]$Update,
    [switch]$WithAssets
)

$ErrorActionPreference = "Stop"

$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$SkillCreatorDir = Split-Path -Parent $ScriptDir
$TemplatesDir = Join-Path $SkillCreatorDir "assets\templates"
$SkillsDir = Split-Path -Parent $SkillCreatorDir   # repo root(skill 資料夾直接放在根目錄下)
$ProjectRoot = $SkillsDir

if ($Name -notmatch '^[a-z0-9]+(-[a-z0-9]+)*$') {
    throw "錯誤:skill 名稱必須是 kebab-case(全小寫、數字、以 - 連接),收到:$Name"
}

$SkillDir = Join-Path $SkillsDir $Name

if ((Test-Path $SkillDir) -and -not $Update) {
    throw "錯誤:$SkillDir 已存在。若要補內容,請加上 -Update。"
}
if ((-not (Test-Path $SkillDir)) -and $Update) {
    throw "錯誤:$SkillDir 不存在,無法用 -Update。請不加 -Update 重新執行以建立新 skill。"
}

function Render-Template {
    param([string]$TemplateName, [hashtable]$Replacements)
    $text = Get-Content -Raw -Encoding UTF8 (Join-Path $TemplatesDir $TemplateName)
    foreach ($key in $Replacements.Keys) {
        # -replace 的替換字串會把 $ 當特殊字元(如 $1、$&),先把 $ 轉成 $$ 跳脫
        $safeValue = [string]$Replacements[$key] -replace '\$', '$$$$'
        $text = $text -replace [regex]::Escape("{{$key}}"), $safeValue
    }
    return $text
}

function Write-IfAbsent {
    param([string]$Path, [string]$Content)
    if (Test-Path $Path) {
        return "已存在,略過"
    }
    $parent = Split-Path -Parent $Path
    if ($parent -and -not (Test-Path $parent)) {
        New-Item -ItemType Directory -Force -Path $parent | Out-Null
    }
    Set-Content -Path $Path -Value $Content -Encoding UTF8 -NoNewline
    return "已建立"
}

function Write-DirPlaceholderIfEmpty {
    # 只有「資料夾不存在,或存在但完全沒有任何檔案」時才補 .gitkeep;
    # 已經有其他真實內容(例如 references/xxx.md)就不要再塞一個多餘的 .gitkeep。
    param([string]$DirPath)
    $hasContent = (Test-Path $DirPath) -and ((Get-ChildItem $DirPath -Force | Measure-Object).Count -gt 0)
    if ($hasContent) {
        return "已有內容,略過"
    }
    return (Write-IfAbsent (Join-Path $DirPath ".gitkeep") "")
}

function Ensure-GitignoreRules {
    $gitignorePath = Join-Path $ProjectRoot ".gitignore"
    $snippetLines = Get-Content (Join-Path $TemplatesDir "gitignore.template") | Where-Object { $_.Trim() -ne "" }
    $existingLines = @()
    if (Test-Path $gitignorePath) {
        $existingLines = Get-Content $gitignorePath
    }
    $missing = $snippetLines | Where-Object { $existingLines -notcontains $_ }
    if (-not $missing) { return $false }
    Add-Content -Path $gitignorePath -Value ""
    Add-Content -Path $gitignorePath -Value "# skill 開發期鷹架(.dev/):保留結構,忽略敏感值與暫存內容"
    foreach ($line in $missing) {
        Add-Content -Path $gitignorePath -Value $line
    }
    return $true
}

$today = Get-Date -Format "yyyy-MM-dd"
$report = @()

$stateSection = @'

## 自管狀態

- 讀取時機:TODO(例如每次被觸發時先讀 `STATE.md`;若目前未使用,寫「目前未使用,保留給未來需要跨對話狀態時使用」)
- 寫回時機:TODO(例如完成一次任務後更新 `STATE.md`)
'@

$skillMd = Render-Template -TemplateName "SKILL.md.template" -Replacements @{ skill_name = $Name; STATE_SECTION = $stateSection }
$report += [pscustomobject]@{ Item = "SKILL.md"; Status = (Write-IfAbsent (Join-Path $SkillDir "SKILL.md") $skillMd) }

$stateMd = Render-Template -TemplateName "STATE.md.template" -Replacements @{ skill_name = $Name }
$report += [pscustomobject]@{ Item = "STATE.md"; Status = (Write-IfAbsent (Join-Path $SkillDir "STATE.md") $stateMd) }

$baselineDirs = @("references", "scripts")
if ($WithAssets) { $baselineDirs += "assets" }
foreach ($dirName in $baselineDirs) {
    $dirPath = Join-Path $SkillDir $dirName
    $report += [pscustomobject]@{ Item = "$dirName/"; Status = (Write-DirPlaceholderIfEmpty $dirPath) }
}

$planMd = Render-Template -TemplateName "plan_decision-log.md.template" -Replacements @{ skill_name = $Name; date = $today }
$report += [pscustomobject]@{ Item = ".dev/plan/decision-log.md"; Status = (Write-IfAbsent (Join-Path $SkillDir ".dev\plan\decision-log.md") $planMd) }

$handoffMd = Render-Template -TemplateName "plan_handoff.md.template" -Replacements @{ skill_name = $Name }
$report += [pscustomobject]@{ Item = ".dev/plan/handoff.md"; Status = (Write-IfAbsent (Join-Path $SkillDir ".dev\plan\handoff.md") $handoffMd) }

foreach ($sub in @("input", "output")) {
    $dirPath = Join-Path $SkillDir ".dev\tests\$sub"
    $report += [pscustomobject]@{ Item = ".dev/tests/$sub/"; Status = (Write-DirPlaceholderIfEmpty $dirPath) }
}

$tmpDir = Join-Path $SkillDir ".dev\tmp"
$report += [pscustomobject]@{ Item = ".dev/tmp/"; Status = (Write-DirPlaceholderIfEmpty $tmpDir) }

$envExample = Join-Path $SkillDir ".dev\env\.env.example"
$report += [pscustomobject]@{ Item = ".dev/env/.env.example"; Status = (Write-IfAbsent $envExample "# TODO: 列出需要的環境變數名稱,值留空或填假值`n") }

$gitignoreUpdated = Ensure-GitignoreRules

$mode = if ($Update) { "更新" } else { "建立" }
Write-Host "skill-creator:$mode $Name/ 完成"
foreach ($r in $report) {
    Write-Host "  - $($r.Item): $($r.Status)"
}
$gitignoreMsg = if ($gitignoreUpdated) { "已更新" } else { "規則已存在,未變更" }
Write-Host "  - .gitignore: $gitignoreMsg"
Write-Host ""
Write-Host "下一步:"
Write-Host "  1. 填寫 $Name/SKILL.md 的 description(TRIGGER/SKIP)"
Write-Host "  2. powershell -File `"$ScriptDir\validate_skill.ps1`" -Path $Name"
Write-Host "  3. 更新 README.md 的 skill 索引"
