# -*- coding: utf-8 -*-
# SoloStone 0.6.0 中文补丁一键部署（PowerShell 5.1，无需 Python）
# 汉化涉及两个文件：
#   SoloStone.Plugin.dll    界面文案
#   SabberStoneCore.dll     卡牌库（卡名等）
# 流程：备份现有文件 -> 替换 -> 调用 sync_hash.ps1 同步启动器校验哈希。
# 使用前请先退出 SoloStone 启动器和炉石客户端。

param(
    [switch]$Restore,               # 还原为官方原版 DLL（从启动器 payload 取回），并同步哈希
    [switch]$DryRun                 # 只显示将要执行的操作，不写入
)

$ErrorActionPreference = "Stop"
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$repo = $here  # 成品目录自包含：DLL 与脚本同目录

$files = @(
    @{ Src = (Join-Path $repo "SoloStone.Plugin.dll");    Rel = "BepInEx\plugins\SoloStone.Plugin.dll";    Key = "plugin" },
    @{ Src = (Join-Path $repo "SabberStoneCore.dll");     Rel = "BepInEx\plugins\SabberStoneCore.dll";     Key = "SabberStoneCore" }
)

# 还原来源：启动器安装时自带的原版 DLL（payload 目录），而不是游戏目录里
# 可能被反复覆盖过的 .bak —— 备份文件本身也可能已经是中文 DLL。
$officialHash = @{
    plugin          = "2225A89C45C5D7882CF078F8B2E392F191504B3DB879A33EC9B21A1BE6ED4F0F"
    SabberStoneCore = "ED669FC870C377BBFFE740F727C02F2B3A42D5C88F565269A21980893F00B63C"
}

function Restore-Official {
    $local = $env:LOCALAPPDATA
    if (-not $local) { throw "找不到 %LOCALAPPDATA%" }
    $payload = Join-Path $local "SoloStone\app\payload\BepInEx\plugins"
    $stamp = Get-Date -Format "yyyyMMdd-HHmmss"
    $plan = @()

    Write-Host "还原来源: $payload" -ForegroundColor Cyan
    foreach ($f in $files) {
        $src = Join-Path $payload (Split-Path -Leaf $f.Rel)
        if (-not (Test-Path -LiteralPath $src)) { throw "启动器 payload 缺少原版文件: $src" }
        $hash = (Get-FileHash -LiteralPath $src -Algorithm SHA256).Hash.ToUpper()
        $expect = $officialHash[$f.Key]
        if ($hash -ne $expect) {
            throw "payload 里的 $($f.Key) 哈希不是官方 0.6.0 原版（$hash），拒绝还原。请重新安装 SoloStone 0.6.0 后再试。"
        }
        $dst = Join-Path $clientPath $f.Rel
        if (-not (Test-Path -LiteralPath $dst)) { throw "游戏目录下找不到: $dst" }
        $plan += [pscustomobject]@{
            Key = $f.Key
            Src = $src
            Dst = $dst
            Hash = $hash
            Backup = "$dst.bak.zh.$stamp"
        }
    }

    foreach ($p in $plan) {
        Write-Host "$($p.Key):"
        Write-Host "   原版 : $($p.Src)"
        Write-Host "   哈希 : $($p.Hash)"
        Write-Host "   目标 : $($p.Dst)"
        Write-Host "   备份 : $($p.Backup)  (当前中文 DLL)"
    }

    $running = Get-Process -Name "Hearthstone","SoloStone" -ErrorAction SilentlyContinue
    if ($running) {
        Write-Host ""
        Write-Host "警告：检测到游戏/启动器仍在运行，请先退出再还原。" -ForegroundColor Yellow
    }
    if ($DryRun) {
        Write-Host ""
        Write-Host "[--DryRun] 仅显示，未修改任何文件。"
        return
    }

    Write-Host ""
    Write-Host "1/3 备份当前中文 DLL ..."
    foreach ($p in $plan) { Copy-Item -LiteralPath $p.Dst -Destination $p.Backup }
    Write-Host "2/3 还原官方原版 DLL ..."
    foreach ($p in $plan) { Copy-Item -LiteralPath $p.Src -Destination $p.Dst -Force }
    Write-Host "3/3 同步哈希 ..."
    & (Join-Path $here "sync_hash.ps1")

    $after = (Get-Content $installJson -Raw -Encoding UTF8 | ConvertFrom-Json).payload
    $mismatch = @()
    foreach ($p in $plan) {
        $actual = if ($p.Key -eq "plugin") { $after.pluginSha256 } else { $after.files."BepInEx/plugins/SabberStoneCore.dll" }
        if (-not $actual -or $actual.ToUpper() -ne $p.Hash) {
            $mismatch += "$($p.Key): install.json 是 $actual，期望 $($p.Hash)"
        } else {
            Write-Host "   $($p.Key) 已还原，哈希: $actual"
        }
    }
    if ($mismatch.Count -gt 0) {
        throw ("还原后哈希校验失败：" + ($mismatch -join "；"))
    }
    Write-Host ""
    Write-Host "完成。已还原为 SoloStone 0.6.0 官方原版（英文界面）。" -ForegroundColor Green
    Write-Host "中文 DLL 已备份为 .bak.zh.$stamp；想装回中文，双击本脚本选 1，或复制备份回原位并重跑 sync_hash.bat。"
}

function Get-InstallInfo {
    $local = $env:LOCALAPPDATA
    if (-not $local) { throw "找不到 %LOCALAPPDATA%" }
    $inst = Join-Path $local "SoloStone\install.json"
    if (-not (Test-Path $inst)) { throw "找不到 $inst，请先安装 SoloStone 0.6.0" }
    $data = Get-Content $inst -Raw -Encoding UTF8 | ConvertFrom-Json
    if (-not $data.clientPath) { throw "install.json 里没有 clientPath 字段" }
    return @($inst, $data.clientPath)
}

try {
    $info = Get-InstallInfo
    $installJson = $info[0]
    $clientPath = $info[1]

    if ($Restore) {
        Restore-Official
        exit 0
    }

    $stamp = Get-Date -Format "yyyyMMdd-HHmmss"
    $plan = @()
    foreach ($f in $files) {
        if (-not (Test-Path $f.Src)) { throw "找不到中文文件: $($f.Src)" }
        $dst = Join-Path $clientPath $f.Rel
        if (-not (Test-Path $dst)) { throw "游戏目录下找不到: $dst" }
        $plan += [pscustomobject]@{
            Key     = $f.Key
            Src     = $f.Src
            Dst     = $dst
            Backup  = "$dst.bak.$stamp"
            NewHash = (Get-FileHash $f.Src -Algorithm SHA256).Hash.ToUpper()
            OldHash = (Get-FileHash $dst -Algorithm SHA256).Hash.ToUpper()
        }
    }

    foreach ($p in $plan) {
        Write-Host "$($p.Key):"
        Write-Host "   源   : $($p.Src)"
        Write-Host "   新哈希: $($p.NewHash)"
        Write-Host "   目标 : $($p.Dst)"
        Write-Host "   当前 : $($p.OldHash)"
        Write-Host "   备份 : $($p.Backup)"
    }

    $running = Get-Process -Name "Hearthstone","SoloStone" -ErrorAction SilentlyContinue
    if ($running) {
        Write-Host ""
        Write-Host "警告：检测到游戏/启动器仍在运行，请先退出再部署。" -ForegroundColor Yellow
    }

    if ($DryRun) {
        Write-Host ""
        Write-Host "[--DryRun] 仅显示，未修改任何文件。"
        exit 0
    }

    Write-Host ""
    Write-Host "1/3 备份原文件 ..."
    foreach ($p in $plan) { Copy-Item -LiteralPath $p.Dst -Destination $p.Backup }
    Write-Host "2/3 替换为中文文件 ..."
    foreach ($p in $plan) { Copy-Item -LiteralPath $p.Src -Destination $p.Dst -Force }
    Write-Host "3/3 同步哈希 ..."
    & (Join-Path $here "sync_hash.ps1")

    $after = (Get-Content $installJson -Raw -Encoding UTF8 | ConvertFrom-Json).payload
    $mismatch = @()
    foreach ($p in $plan) {
        $expect = $p.NewHash
        $actual = if ($p.Key -eq "plugin") { $after.pluginSha256 } else { $after.files."BepInEx/plugins/SabberStoneCore.dll" }
        if (-not $actual -or $actual.ToUpper() -ne $expect) {
            $mismatch += "$($p.Key): install.json 是 $actual，期望 $expect"
        } else {
            Write-Host "   $($p.Key) 哈希已同步: $actual"
        }
    }
    if ($mismatch.Count -gt 0) {
        throw ("哈希同步未生效：" + ($mismatch -join "；") + "。请手动运行 sync_hash.bat 排查")
    }

    Write-Host ""
    Write-Host "完成。启动 SoloStone 即可看到中文界面。" -ForegroundColor Green
    Write-Host "如需还原为官方原版，双击一键汉化.bat 选 2；想重新汉化，双击选 1。"
}
catch {
    Write-Host "错误: $_" -ForegroundColor Red
    exit 1
}
