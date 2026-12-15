# -*- coding: utf-8 -*-
# SoloStone 哈希同步脚本（PowerShell 版，无需 Python 环境）
# 汉化替换了两个文件，都要同步启动器校验哈希：
#   BepInEx/plugins/SoloStone.Plugin.dll     -> install.json 的 payload.pluginSha256 + files 条目
#   BepInEx/plugins/SabberStoneCore.dll      -> install.json / app/payload.json 的 files 条目（卡牌库）
# 说明：用“字符串精确替换”而非重写整个 JSON，以保持原文件格式完全不变。

param(
    [string]$DllPath = "",          # 手动指定插件 DLL 路径（可选）
    [string]$CoreDllPath = "",      # 手动指定 SabberStoneCore.dll 路径（可选）
    [switch]$DryRun                 # 只计算显示，不写入
)

$ErrorActionPreference = "Stop"
$PluginRelative = "BepInEx/plugins/SoloStone.Plugin.dll"
$CoreRelative = "BepInEx/plugins/SabberStoneCore.dll"

function Find-SoloStoneDir {
    $local = $env:LOCALAPPDATA
    if ($local) {
        $candidate = Join-Path $local "SoloStone"
        if (Test-Path -LiteralPath (Join-Path $candidate "install.json")) {
            return $candidate
        }
    }
    throw "找不到 %LOCALAPPDATA%\SoloStone\install.json，请手动传入 DLL 路径（-DllPath / -CoreDllPath）"
}

function Resolve-Target {
    param([string]$InstallJsonPath, [string]$ExplicitPath, [string]$Relative)
    if ($ExplicitPath) {
        if (-not (Test-Path -LiteralPath $ExplicitPath)) { throw "指定的 DLL 不存在: $ExplicitPath" }
        return (Resolve-Path -LiteralPath $ExplicitPath).Path
    }
    $data = Get-Content -LiteralPath $InstallJsonPath -Raw -Encoding UTF8 | ConvertFrom-Json
    if (-not $data.clientPath) { throw "install.json 里没有 clientPath 字段" }
    $path = Join-Path $data.clientPath ($Relative -replace '/', '\')
    if (-not (Test-Path -LiteralPath $path)) { throw "在 clientPath 下找不到 DLL: $path" }
    return $path
}

function Update-HashInFile {
    param([string]$Path, [string]$OldHash, [string]$NewHash, [string]$Label)
    if (-not (Test-Path -LiteralPath $Path)) { throw "文件不存在: $Path" }
    if (-not $OldHash) { throw "$Label 的旧哈希为空，无法定位（$Path）" }
    $content = [System.IO.File]::ReadAllText($Path)
    if ($OldHash -ieq $NewHash) {
        Write-Host "  (已是最新，跳过) $Label @ $Path"
        return
    }
    # 大小写不敏感：启动器版本差异可能写小写哈希
    $pattern = [regex]::Escape($OldHash)
    if (-not [regex]::IsMatch($content, $pattern, "IgnoreCase")) {
        throw "在 $Path 中找不到 $Label 的旧哈希 $OldHash，可能文件结构已变化，请手动处理"
    }
    $content = [regex]::Replace($content, $pattern, $NewHash, "IgnoreCase")
    $utf8NoBom = New-Object System.Text.UTF8Encoding($false)
    [System.IO.File]::WriteAllText($Path, $content, $utf8NoBom)
    Write-Host "  已更新: $Label @ $Path"
}

# 备份清理：同目录同前缀的 .bak.* 只保留最近 3 份
function Limit-Backups {
    param([string]$FilePath)
    $dir = Split-Path -Parent $FilePath
    $leaf = Split-Path -Leaf $FilePath
    if (-not (Test-Path -LiteralPath $dir)) { return }
    $old = Get-ChildItem -LiteralPath $dir -Filter "$leaf.bak.*" -File -ErrorAction SilentlyContinue |
        Sort-Object LastWriteTime -Descending | Select-Object -Skip 3
    foreach ($f in $old) { Remove-Item -LiteralPath $f.FullName -Force -ErrorAction SilentlyContinue }
}

try {
    $solostoneDir = Find-SoloStoneDir
    $installJson = Join-Path $solostoneDir "install.json"
    $payloadJson = Join-Path $solostoneDir "app\payload.json"

    # ---- 插件 DLL ----
    $pluginPath = Resolve-Target -InstallJsonPath $installJson -ExplicitPath $DllPath -Relative $PluginRelative
    $newPlugin = (Get-FileHash -LiteralPath $pluginPath -Algorithm SHA256).Hash.ToUpper()

    # ---- 卡牌库 DLL ----
    $corePath = Resolve-Target -InstallJsonPath $installJson -ExplicitPath $CoreDllPath -Relative $CoreRelative
    $newCore = (Get-FileHash -LiteralPath $corePath -Algorithm SHA256).Hash.ToUpper()

    # 每处字段独立读当前值：上次运行中断留下的半成品（一处已更新一处未更新）也能自愈
    $installData = Get-Content -LiteralPath $installJson -Raw -Encoding UTF8 | ConvertFrom-Json
    $payloadData = Get-Content -LiteralPath $payloadJson -Raw -Encoding UTF8 | ConvertFrom-Json
    $oldPlugin = $installData.payload.pluginSha256
    $oldCore = $installData.payload.files."BepInEx/plugins/SabberStoneCore.dll"

    Write-Host "插件 DLL:   $pluginPath"
    Write-Host "  新哈希:   $newPlugin"
    Write-Host "  旧哈希:   $oldPlugin"
    Write-Host "卡牌库 DLL: $corePath"
    Write-Host "  新哈希:   $newCore"
    Write-Host "  旧哈希:   $oldCore"

    if ($DryRun) {
        Write-Host ""
        Write-Host "[--DryRun] 仅计算，未写入任何文件。"
        exit 0
    }

    # 预检：4 处字段的旧哈希必须都能在对应文件里找到（或已是新哈希），
    # 全部通过才动手，避免改一半失败留下不一致的记录。
    # payload.json 里 plugin 哈希可能在 files 条目或 pluginSha256 字段，哪个有读哪个
    $payloadOldPlugin = $payloadData.files."BepInEx/plugins/SoloStone.Plugin.dll"
    if (-not $payloadOldPlugin) { $payloadOldPlugin = $payloadData.pluginSha256 }
    $jobs = @(
        @{ Path = $installJson; Old = $installData.payload.pluginSha256; New = $newPlugin; Label = "plugin" },
        @{ Path = $payloadJson; Old = $payloadOldPlugin;                New = $newPlugin; Label = "plugin" },
        @{ Path = $installJson; Old = $installData.payload.files."BepInEx/plugins/SabberStoneCore.dll"; New = $newCore; Label = "SabberStoneCore" },
        @{ Path = $payloadJson; Old = $payloadData.files."BepInEx/plugins/SabberStoneCore.dll";       New = $newCore; Label = "SabberStoneCore" }
    )
    foreach ($j in $jobs) {
        if (-not (Test-Path -LiteralPath $j.Path)) { throw "文件不存在: $($j.Path)" }
        if (-not $j.Old) { throw "$($j.Label) 的旧哈希为空，无法定位（$($j.Path)）" }
        if ($j.Old -ine $j.New) {
            $content = [System.IO.File]::ReadAllText($j.Path)
            if (-not [regex]::IsMatch($content, [regex]::Escape($j.Old), "IgnoreCase")) {
                throw "在 $($j.Path) 中找不到 $($j.Label) 的旧哈希 $($j.Old)，可能文件结构已变化，已中止（未修改任何文件）"
            }
        }
    }

    # 备份两个 JSON，任一步失败自动还原
    $stamp = Get-Date -Format "yyyyMMdd-HHmmss"
    $backups = @{}
    foreach ($f in @($installJson, $payloadJson)) {
        $bak = "$f.bak.$stamp"
        Copy-Item -LiteralPath $f -Destination $bak
        $backups[$f] = $bak
    }

    Write-Host ""
    Write-Host "正在同步哈希:"
    try {
        foreach ($j in $jobs) {
            Update-HashInFile -Path $j.Path -OldHash $j.Old -NewHash $j.New -Label $j.Label
        }
    }
    catch {
        Write-Host "同步失败，正在还原 install.json / payload.json 备份 ..." -ForegroundColor Yellow
        foreach ($f in $backups.Keys) {
            Copy-Item -LiteralPath $backups[$f] -Destination $f -Force
        }
        throw
    }
    foreach ($f in @($installJson, $payloadJson)) { Limit-Backups -FilePath $f }

    Write-Host ""
    Write-Host "完成。可以启动 SoloStone 验证了。"
}
catch {
    Write-Host "错误: $_" -ForegroundColor Red
    exit 1
}
