# -*- coding: utf-8 -*-
# SoloStone 0.8.1 中文补丁一键部署（PowerShell 5.1，无需 Python）
# 汉化涉及三个文件：
#   SoloStone.Plugin.dll    界面文案
#   SabberStoneCore.dll     卡牌库（卡名等）
#   SoloStone.exe           启动器界面（位于 %LOCALAPPDATA%\SoloStone\app\）
# 流程：备份现有文件 -> 替换 -> 调用 sync_hash.ps1 同步启动器校验哈希 ->
# 清除下载标记（Zone.Identifier），避免无签名 exe 被 SmartScreen 拦截。
# 使用前请先退出 SoloStone 启动器和炉石客户端。
# 反馈 / 交流群：QQ 群 696678494

param(
    [switch]$Restore,               # 还原为官方原版 DLL（从启动器 payload 取回），并同步哈希
    [switch]$DryRun                 # 只显示将要执行的操作，不写入
)

$ErrorActionPreference = "Stop"
Write-Host "反馈 / 交流群：QQ 群 696678494"
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$repo = $here  # 发布包：DLL 与脚本同目录

$files = @(
    @{ Src = (Join-Path $repo "SoloStone.Plugin.dll");    Rel = "BepInEx\plugins\SoloStone.Plugin.dll";    Key = "plugin" },
    @{ Src = (Join-Path $repo "SabberStoneCore.dll");     Rel = "BepInEx\plugins\SabberStoneCore.dll";     Key = "SabberStoneCore" }
)

# 还原来源：启动器安装时自带的原版 DLL（payload 目录），而不是游戏目录里
# 可能被反复覆盖过的 .bak —— 备份文件本身也可能已经是中文 DLL。
$officialHash = @{
    plugin          = "47EF44203809D6221A2179E79B91288E1B827F8DFD9320E35E1F5E269B19F1EC"
    SabberStoneCore = "13DD6CB4BF5FA8EB55E3CE6F8DE371F96C87F7947B2C8C4368217BDEAA154185"
}

$zhPluginHash = "EB6D6ABB6FBEFAD1BE86B12F17DCA1944AB3EA6CE7DA915BB3DFC212AD976BCD"
$zhCoreHash = "50E00E76928F7C97F29F4FBDB8772DFAD741336F49005484C3F4D557C06D3223"
$zhHash = @{ plugin = $zhPluginHash; SabberStoneCore = $zhCoreHash }

# 允许直接升级的旧中文版哈希（适配 SoloStone 0.8.0/0.8.1 的旧汉化版全历史，
# 按文件分别收集；更早版本不在列表内，先把 SoloStone 更新到 0.8.1 再运行本补丁）。
$allowedOldPluginHashes = @()
$allowedOldCoreHashes = @()

# 启动器汉化：替换 %LOCALAPPDATA%\SoloStone\app\SoloStone.exe（payload 校验清单不含它本身）。
# 哈希不认识时只警告跳过，不中断 DLL 汉化；还原时从安装时备份的官方 exe 恢复。
$launcherOfficialHash = "BB5F75A04341EF4ACFE481BFFE33A4445A49A34D983333BBDC80A4F598391D38"
$launcherZhHash = "750BFDC6010D75047E30E0678CE42E2BDE06DAB4D623CF9E0CE3FF37B3C03F11"
$launcherPrevZhHashes = @()

# 备份清理：同目录同前缀的 .bak.* 只保留最近 3 份（只删本脚本生成的模式）
function Limit-Backups {
    param([string]$FilePath)
    $dir = Split-Path -Parent $FilePath
    $leaf = Split-Path -Leaf $FilePath
    if (-not (Test-Path -LiteralPath $dir)) { return }
    $old = Get-ChildItem -LiteralPath $dir -Filter "$leaf.bak.*" -File -ErrorAction SilentlyContinue |
        Sort-Object LastWriteTime -Descending | Select-Object -Skip 3
    foreach ($f in $old) { Remove-Item -LiteralPath $f.FullName -Force -ErrorAction SilentlyContinue }
}

# 清除「来自互联网」下载标记（Zone.Identifier ADS）：补丁包从网上下载，
# 替换进去的无签名 exe/DLL 若带着标记，首次启动会被 Defender SmartScreen
# 拦截（「Windows 已保护你的电脑」）。失败不阻断安装，仅提示手动放行。
function Clear-DownloadMark {
    param([string[]]$Paths)
    foreach ($path in $Paths) {
        if (-not $path -or -not (Test-Path -LiteralPath $path)) { continue }
        try {
            Unblock-File -LiteralPath $path -ErrorAction Stop
        } catch {
            Write-Host "提示：未能清除 $path 的下载标记；若启动时被 SmartScreen 拦截，点「更多信息 -> 仍要运行」即可。" -ForegroundColor Yellow
        }
    }
}

function Install-Launcher {
    param([string]$Stamp)
    $dst = Join-Path $env:LOCALAPPDATA "SoloStone\app\SoloStone.exe"
    $src = Join-Path $repo "SoloStone.exe"
    if (-not (Test-Path -LiteralPath $src)) { Write-Host "补丁包里没有启动器汉化文件，跳过启动器汉化。" -ForegroundColor Yellow; return $null }
    if (-not (Test-Path -LiteralPath $dst)) { Write-Host "找不到启动器 $dst，跳过启动器汉化。" -ForegroundColor Yellow; return $null }
    $newHash = (Get-FileHash -LiteralPath $src -Algorithm SHA256).Hash.ToUpper()
    if ($newHash -ne $launcherZhHash) { Write-Host "补丁包里的启动器哈希与预期不一致，跳过启动器汉化。" -ForegroundColor Yellow; return $null }
    $oldHash = (Get-FileHash -LiteralPath $dst -Algorithm SHA256).Hash.ToUpper()
    if ($oldHash -eq $launcherZhHash) { Write-Host "启动器已是中文版，跳过替换。"; if (-not $DryRun) { Clear-DownloadMark -Paths @($dst) }; return $null }
    if (($oldHash -ne $launcherOfficialHash) -and ($launcherPrevZhHashes -notcontains $oldHash)) {
        Write-Host "当前启动器不是 0.8.1 官方版（哈希 $oldHash），跳过启动器汉化以免装错版本。" -ForegroundColor Yellow
        return $null
    }
    if ($DryRun) { Write-Host "[--DryRun] 将汉化启动器: $dst"; return $null }
    $sourceName = if ($oldHash -eq $launcherOfficialHash) { "官方原版" } else { "旧中文版" }
    Copy-Item -LiteralPath $dst -Destination "$dst.bak.$Stamp"
    Copy-Item -LiteralPath $src -Destination $dst -Force
    Clear-DownloadMark -Paths @($dst)
    Write-Host "启动器已汉化（$sourceName 备份为 SoloStone.exe.bak.$Stamp）。"
    Limit-Backups -FilePath $dst
    return [pscustomobject]@{ Dst = $dst; Backup = "$dst.bak.$Stamp" }
}

function Restore-Launcher {
    param([string]$Stamp)
    $dst = Join-Path $env:LOCALAPPDATA "SoloStone\app\SoloStone.exe"
    if (-not (Test-Path -LiteralPath $dst)) { return }
    $curHash = (Get-FileHash -LiteralPath $dst -Algorithm SHA256).Hash.ToUpper()
    if ($curHash -eq $launcherOfficialHash) { Write-Host "启动器已是官方原版，跳过替换。"; if (-not $DryRun) { Clear-DownloadMark -Paths @($dst) }; return }
    if (($curHash -ne $launcherZhHash) -and ($launcherPrevZhHashes -notcontains $curHash)) {
        Write-Host "当前启动器既不是官方原版也不是本中文版，跳过启动器还原。" -ForegroundColor Yellow
        return
    }
    $bak = Get-ChildItem -LiteralPath (Split-Path -Parent $dst) -Filter "SoloStone.exe.bak.*" -ErrorAction SilentlyContinue |
        Sort-Object LastWriteTime -Descending |
        Where-Object { (Get-FileHash -LiteralPath $_.FullName -Algorithm SHA256).Hash.ToUpper() -eq $launcherOfficialHash } |
        Select-Object -First 1
    if (-not $bak) {
        Write-Host "找不到官方启动器备份，无法还原启动器；重装 SoloStone 0.8.1 可恢复英文启动器。" -ForegroundColor Yellow
        return
    }
    if ($DryRun) { Write-Host "[--DryRun] 将还原启动器: $($bak.FullName) -> $dst"; return }
    Copy-Item -LiteralPath $dst -Destination "$dst.bak.zh.$Stamp"
    Copy-Item -LiteralPath $bak.FullName -Destination $dst -Force
    Clear-DownloadMark -Paths @($dst)
    Write-Host "启动器已还原为官方原版。"
    Limit-Backups -FilePath $dst
    return [pscustomobject]@{ Dst = $dst; Backup = "$dst.bak.zh.$Stamp" }
}


function Get-WatermarkMarker {
    param([string]$ClientPath)
    return (Join-Path $ClientPath "BepInEx\config\solostone-hide-watermark.txt")
}

# 写入前询问（非交互宿主 Read-Host 会抛错，捕获后默认保持不变）
function Ask-Watermark {
    param([string]$ClientPath)
    $marker = Get-WatermarkMarker -ClientPath $ClientPath
    $hidden = Test-Path -LiteralPath $marker
    $state = if ($hidden) { "当前：隐藏" } else { "当前：显示" }
    Write-Host ""
    try {
        $ans = Read-Host "作者水印 SoloStone Offline Mod（$state）。输入 y 隐藏，n 显示，直接回车保持不变"
    } catch {
        Write-Host "非交互环境，跳过水印询问（保持不变，$state）。"
        return "keep"
    }
    if ($ans -eq "y" -or $ans -eq "Y") { return "hide" }
    if ($ans -eq "n" -or $ans -eq "N") { return "show" }
    return "keep"
}

function Apply-Watermark {
    param([string]$ClientPath, [string]$Choice)
    $cfgDir = Join-Path $ClientPath "BepInEx\config"
    $marker = Get-WatermarkMarker -ClientPath $ClientPath
    if ($Choice -eq "hide") {
        if (-not (Test-Path -LiteralPath $cfgDir)) { New-Item -ItemType Directory -Path $cfgDir | Out-Null }
        Set-Content -LiteralPath $marker -Value "hide" -Encoding ASCII
        Write-Host "水印已设为隐藏（删除 $marker 可恢复显示）。"
    } elseif ($Choice -eq "show") {
        if (Test-Path -LiteralPath $marker) { Remove-Item -LiteralPath $marker -Force }
        Write-Host "水印已设为显示。"
    } else {
        $state = if (Test-Path -LiteralPath $marker) { "隐藏" } else { "显示" }
        Write-Host "水印设置保持不变（$state）。"
    }
}

function Assert-NotRunning {
    $running = Get-Process -Name "Hearthstone","SoloStone" -ErrorAction SilentlyContinue
    if ($running) {
        throw "检测到游戏/启动器仍在运行，请先完全退出 SoloStone 和炉石客户端再操作。"
    }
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
            throw "payload 里的 $($f.Key) 哈希不是官方 0.8.1 原版（$hash），拒绝还原。请重新安装 SoloStone 0.8.1 后再试。"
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

    Assert-NotRunning
    $marker = Get-WatermarkMarker -ClientPath $clientPath
    if ($DryRun) {
        Write-Host ""
        Write-Host "[--DryRun] 将还原启动器（若为中文版）: $(Join-Path $env:LOCALAPPDATA 'SoloStone\app\SoloStone.exe')"
        if (Test-Path -LiteralPath $marker) { Write-Host "[--DryRun] 将删除水印标记文件: $marker" }
        Write-Host "[--DryRun] 仅显示，未修改任何文件。"
        return
    }

    $launcherSwap = $null
    try {
        Write-Host ""
        Write-Host "1/3 备份当前中文 DLL ..."
        foreach ($p in $plan) { Copy-Item -LiteralPath $p.Dst -Destination $p.Backup }
        Write-Host "2/3 还原官方原版 DLL ..."
        foreach ($p in $plan) { Copy-Item -LiteralPath $p.Src -Destination $p.Dst -Force }
        Clear-DownloadMark -Paths @($plan | ForEach-Object { $_.Dst })
        Write-Host "3/3 同步哈希 ..."
        & (Join-Path $here "sync_hash.ps1")
        $launcherSwap = Restore-Launcher -Stamp $stamp
        if (Test-Path -LiteralPath $marker) {
            Remove-Item -LiteralPath $marker -Force
            Write-Host "已删除水印标记文件（还原后水印设置一并清除）。"
        }
    } catch {
        Write-Host "还原失败，正在回滚到还原前状态 ..." -ForegroundColor Yellow
        foreach ($p in $plan) {
            if (Test-Path -LiteralPath $p.Backup) { Copy-Item -LiteralPath $p.Backup -Destination $p.Dst -Force }
        }
        if ($launcherSwap -and (Test-Path -LiteralPath $launcherSwap.Backup)) {
            Copy-Item -LiteralPath $launcherSwap.Backup -Destination $launcherSwap.Dst -Force
        }
        Clear-DownloadMark -Paths (@($plan | ForEach-Object { $_.Dst }) + @($(if ($launcherSwap) { $launcherSwap.Dst })))
        try { & (Join-Path $here "sync_hash.ps1") } catch { Write-Host "回滚后哈希同步失败，请重跑一键汉化.bat。" -ForegroundColor Yellow }
        throw "还原失败已回滚（文件恢复为操作前状态，可重跑一键汉化.bat）：$_"
    }
    foreach ($p in $plan) { Limit-Backups -FilePath $p.Dst }

    $after = (Get-Content -LiteralPath $installJson -Raw -Encoding UTF8 | ConvertFrom-Json).payload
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
    Write-Host "完成。已还原为 SoloStone 0.8.1 官方原版（英文界面）。" -ForegroundColor Green
    Write-Host "中文 DLL 已备份为 .bak.zh.$stamp；想装回中文，双击一键汉化.bat 选 1 即可。"
}

function Get-InstallInfo {
    $local = $env:LOCALAPPDATA
    if (-not $local) { throw "找不到 %LOCALAPPDATA%" }
    $inst = Join-Path $local "SoloStone\install.json"
    if (-not (Test-Path -LiteralPath $inst)) { throw "找不到 $inst，请先安装 SoloStone 0.8.1" }
    $data = Get-Content -LiteralPath $inst -Raw -Encoding UTF8 | ConvertFrom-Json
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
        if (-not (Test-Path -LiteralPath $f.Src)) { throw "找不到中文文件: $($f.Src)" }
        $dst = Join-Path $clientPath $f.Rel
        if (-not (Test-Path -LiteralPath $dst)) { throw "游戏目录下找不到: $dst" }
        $plan += [pscustomobject]@{
            Key     = $f.Key
            Src     = $f.Src
            Dst     = $dst
            Backup  = "$dst.bak.$stamp"
            NewHash = (Get-FileHash -LiteralPath $f.Src -Algorithm SHA256).Hash.ToUpper()
            OldHash = (Get-FileHash -LiteralPath $dst -Algorithm SHA256).Hash.ToUpper()
        }
    }

    foreach ($p in $plan) {
        $allowedOld = if ($p.Key -eq "plugin") { $allowedOldPluginHashes } else { $allowedOldCoreHashes }
        if ($p.OldHash -ne $officialHash[$p.Key] -and $p.OldHash -ne $zhHash[$p.Key] -and ($allowedOld -notcontains $p.OldHash)) {
            throw "当前 $($p.Key) 不是 SoloStone 0.8.1 官方版也不是本中文版（哈希 $($p.OldHash)）。本补丁只适配 0.8.1，已中止以免装错版本。请先把 SoloStone 更新到 0.8.1 再运行。"
        }
        if ($p.NewHash -ne $zhHash[$p.Key]) {
            throw "补丁包里的 $($p.Key) 哈希与预期中文版不一致（$($p.NewHash)），文件可能损坏，已中止。"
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

    Assert-NotRunning

    if ($DryRun) {
        Write-Host ""
        Write-Host "[--DryRun] 将汉化启动器（若为官方版或旧中文版）: $(Join-Path $env:LOCALAPPDATA 'SoloStone\app\SoloStone.exe')"
        Write-Host "[--DryRun] 将询问作者水印显示/隐藏（标记文件: $(Get-WatermarkMarker -ClientPath $clientPath)）"
        Write-Host "[--DryRun] 仅显示，未修改任何文件。"
        exit 0
    }

    # 水印先问好，写入段不再有交互
    $watermarkChoice = Ask-Watermark -ClientPath $clientPath

    $launcherSwap = $null
    try {
        Write-Host ""
        Write-Host "1/3 备份原文件 ..."
        foreach ($p in $plan) { Copy-Item -LiteralPath $p.Dst -Destination $p.Backup }
        Write-Host "2/3 替换为中文文件 ..."
        foreach ($p in $plan) { Copy-Item -LiteralPath $p.Src -Destination $p.Dst -Force }
        Clear-DownloadMark -Paths @($plan | ForEach-Object { $_.Dst })
        Write-Host "3/3 同步哈希 ..."
        & (Join-Path $here "sync_hash.ps1")
        $launcherSwap = Install-Launcher -Stamp $stamp
        Apply-Watermark -ClientPath $clientPath -Choice $watermarkChoice
    } catch {
        Write-Host "安装失败，正在回滚到安装前状态 ..." -ForegroundColor Yellow
        foreach ($p in $plan) {
            if (Test-Path -LiteralPath $p.Backup) { Copy-Item -LiteralPath $p.Backup -Destination $p.Dst -Force }
        }
        if ($launcherSwap -and (Test-Path -LiteralPath $launcherSwap.Backup)) {
            Copy-Item -LiteralPath $launcherSwap.Backup -Destination $launcherSwap.Dst -Force
        }
        Clear-DownloadMark -Paths (@($plan | ForEach-Object { $_.Dst }) + @($(if ($launcherSwap) { $launcherSwap.Dst })))
        try { & (Join-Path $here "sync_hash.ps1") } catch { Write-Host "回滚后哈希同步失败，请重跑一键汉化.bat。" -ForegroundColor Yellow }
        throw "安装失败已回滚（文件恢复为操作前状态，可重跑一键汉化.bat）：$_"
    }
    foreach ($p in $plan) { Limit-Backups -FilePath $p.Dst }

    $after = (Get-Content -LiteralPath $installJson -Raw -Encoding UTF8 | ConvertFrom-Json).payload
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
        throw ("哈希同步未生效：" + ($mismatch -join "；") + "。请重跑一键汉化.bat，或手动运行 sync_hash.ps1 排查")
    }

    Write-Host ""
    Write-Host "完成。启动 SoloStone 即可看到中文界面。" -ForegroundColor Green
    Write-Host "如需还原为官方原版，双击一键汉化.bat 选 2；想重新汉化，双击选 1。"
}
catch {
    Write-Host "错误: $_" -ForegroundColor Red
    exit 1
}
