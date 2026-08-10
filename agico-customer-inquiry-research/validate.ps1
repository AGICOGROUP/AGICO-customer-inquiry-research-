<#
.SYNOPSIS
    买家背调报告校验脚本 - 极简 PowerShell 兜底版
.DESCRIPTION
    仅在 Python 不可用时启用。此版本仅做 3 项最基础校验:
    1. 占位符残留检查
    2. 9 章存在与顺序检查
    3. 重复"综合评分与决策"章节检查

    完整校验(表格行数/未查到比例/评分算术/来源覆盖)请使用 validate.py
.PARAMETER HtmlPath
    要校验的 HTML 报告路径
.EXAMPLE
    powershell.exe -ExecutionPolicy Bypass -File validate.ps1 report.html
#>
param(
    [Parameter(Mandatory=$true, Position=0)]
    [string]$HtmlPath
)

if (-not (Test-Path $HtmlPath)) {
    Write-Output "FAIL: 文件不存在 $HtmlPath"
    exit 1
}

$html = Get-Content -Path $HtmlPath -Raw -Encoding UTF8
$hardFailures = @()
$requiredChapters = @("一","二","三","四","五","六","七","八","九")

# ============ 检查 1: 占位符残留 ============
$placeholderMatches = $html -split '\{\{' | Where-Object { $_ -match '^[A-Z_0-9]+\}\}' }
$residues = @()
foreach ($p in $placeholderMatches) {
    if ($p -match '^([A-Z_0-9]+)\}\}') {
        $residues += "{{$($Matches[1])}}"
    }
}
$residues = @($residues | Sort-Object -Unique)
if ($residues.Count -gt 0) {
    $hardFailures += "H1: HTML 中残留未替换的占位符: $($residues -join ',')"
}

# ============ 检查 2: 9 章是否存在且顺序连续 ============
# 用 -split 和字符串匹配代替正则类方法
$foundChapters = @()
foreach ($ch in $requiredChapters) {
    # 简化: 只要 HTML 包含 "class=`"num`"...>X</span>" 这样的组合就算存在
    $searchStr = ">$ch</span>"
    if ($html -like "*$searchStr*") {
        $foundChapters += $ch
    }
}
$missingChapters = @($requiredChapters | Where-Object { $foundChapters -notcontains $_ })
if ($missingChapters.Count -gt 0) {
    $hardFailures += "H3: 缺失章节: $($missingChapters -join ',')"
}

# ============ 检查 3: 重复"综合评分与决策"章节 ============
if ($html -like "*综合评分与决策*") {
    $hardFailures += "H4: 报告中存在'综合评分与决策'独立章节, 与顶部评分总览卡片重复, 请删除底部章节。"
}

# ============ 输出 ============
Write-Output ("=" * 70)
Write-Output "买家背调报告校验 [极简 PowerShell 版]"
Write-Output "校验文件: $HtmlPath"
Write-Output "文件大小: $($html.Length) 字符"
Write-Output "结果: $(if ($hardFailures.Count -eq 0) { '通过' } else { '未通过' })"
Write-Output "硬失败: $($hardFailures.Count) 项"

if ($hardFailures.Count -gt 0) {
    Write-Output ""
    Write-Output "[硬失败明细]"
    foreach ($f in $hardFailures) { Write-Output "  $f" }
}

Write-Output ""
Write-Output "-- 提示 --"
Write-Output "本极简版仅覆盖 3 项核心校验。完整校验(9 项)请使用: python validate.py $HtmlPath"

if ($hardFailures.Count -gt 0) { exit 1 } else { exit 0 }
