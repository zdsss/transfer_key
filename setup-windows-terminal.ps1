# Claude Code API Key Selector - 一键配置脚本
# 在 PowerShell 中运行此脚本以完成所有配置

Write-Host "`n=== Claude Code API Key Selector 一键配置 ===`n" -ForegroundColor Cyan

# 1. 检查 Python
Write-Host "1. 检查 Python..." -ForegroundColor Yellow
try {
    $pythonVersion = python --version 2>&1
    Write-Host "   ✓ Python 已安装: $pythonVersion" -ForegroundColor Green
} catch {
    Write-Host "   ✗ Python 未安装或不在 PATH 中" -ForegroundColor Red
    Write-Host "   请先安装 Python: https://www.python.org/downloads/" -ForegroundColor Yellow
    exit 1
}

# 2. 检查脚本文件
Write-Host "`n2. 检查脚本文件..." -ForegroundColor Yellow
$scriptPath = "D:\Program\tools\llmtest\claude-key-selector.py"
if (Test-Path $scriptPath) {
    Write-Host "   ✓ 脚本文件存在" -ForegroundColor Green
} else {
    Write-Host "   ✗ 脚本文件不存在: $scriptPath" -ForegroundColor Red
    exit 1
}

# 3. 设置执行策略
Write-Host "`n3. 设置 PowerShell 执行策略..." -ForegroundColor Yellow
try {
    Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser -Force
    Write-Host "   ✓ 执行策略已设置" -ForegroundColor Green
} catch {
    Write-Host "   ! 执行策略设置失败，可能需要管理员权限" -ForegroundColor Yellow
}

# 4. 创建 Profile 目录
Write-Host "`n4. 创建 PowerShell Profile 目录..." -ForegroundColor Yellow
$profileDir = Split-Path -Parent $PROFILE
if (-not (Test-Path $profileDir)) {
    New-Item -Path $profileDir -ItemType Directory -Force | Out-Null
    Write-Host "   ✓ 目录已创建: $profileDir" -ForegroundColor Green
} else {
    Write-Host "   ✓ 目录已存在" -ForegroundColor Green
}

# 5. 创建或更新 Profile
Write-Host "`n5. 配置 PowerShell Profile..." -ForegroundColor Yellow
$profileContent = @"
# Claude Code API Key Selector - PowerShell 全局配置

# 创建 ckey 函数
function ckey {
    python D:\Program\tools\llmtest\claude-key-selector.py `$args
}

# 使用方法：
#   ckey              # 交互式选择
#   ckey show         # 查看当前配置
#   ckey list         # 列出所有 keys
#   ckey MY           # 直接切换到 MY
#   ckey ClaudeCN     # 直接切换到 ClaudeCN
"@

if (Test-Path $PROFILE) {
    $existingContent = Get-Content $PROFILE -Raw
    if ($existingContent -notmatch "function ckey") {
        Add-Content -Path $PROFILE -Value "`n$profileContent"
        Write-Host "   ✓ 已添加 ckey 函数到现有 Profile" -ForegroundColor Green
    } else {
        Write-Host "   ✓ ckey 函数已存在" -ForegroundColor Green
    }
} else {
    Set-Content -Path $PROFILE -Value $profileContent
    Write-Host "   ✓ 已创建 Profile: $PROFILE" -ForegroundColor Green
}

# 6. 加载 Profile
Write-Host "`n6. 加载配置..." -ForegroundColor Yellow
. $PROFILE
Write-Host "   ✓ 配置已加载" -ForegroundColor Green

# 7. 测试 ckey 命令
Write-Host "`n7. 测试 ckey 命令..." -ForegroundColor Yellow
try {
    $testResult = ckey show 2>&1
    Write-Host "   ✓ ckey 命令可用" -ForegroundColor Green
} catch {
    Write-Host "   ✗ ckey 命令测试失败" -ForegroundColor Red
}

# 完成
Write-Host "`n=== 配置完成！ ===`n" -ForegroundColor Cyan
Write-Host "现在你可以使用以下命令：" -ForegroundColor White
Write-Host "  ckey              # 交互式选择" -ForegroundColor Gray
Write-Host "  ckey show         # 查看当前配置" -ForegroundColor Gray
Write-Host "  ckey list         # 列出所有 keys" -ForegroundColor Gray
Write-Host "  ckey MY           # 切换到 MY" -ForegroundColor Gray
Write-Host "  ckey ClaudeCN     # 切换到 ClaudeCN" -ForegroundColor Gray
Write-Host "`n测试一下：" -ForegroundColor Yellow
Write-Host "  ckey show`n" -ForegroundColor Cyan
