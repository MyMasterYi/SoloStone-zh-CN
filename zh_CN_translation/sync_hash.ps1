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
        if (Test-Path (Join-Path $candidate "install.json")) {
            return $candidate
        }
    }
    throw "找不到 %LOCALAPPDATA%\SoloStone\install.json，请手动传入 DLL 路径（-DllPath / -CoreDllPath）"
}

function Resolve-Target {
    param([string]$InstallJsonPath, [string]$ExplicitPath, [string]$Relative)
    if ($ExplicitPath) {
        if (-not (Test-Path $ExplicitPath)) { throw "指定的 DLL 不存在: $ExplicitPath" }
        return (Resolve-Path $ExplicitPath).Path
    }
    $data = Get-Content $InstallJsonPath -Raw -Encoding UTF8 | ConvertFrom-Json
    if (-not $data.clientPath) { throw "install.json 里没有 clientPath 字段" }
    $path = Join-Path $data.clientPath ($Relative -replace '/', '\')
    if (-not (Test-Path $path)) { throw "在 clientPath 下找不到 DLL: $path" }
    return $path
}

function Update-HashInFile {
    param([string]$Path, [string]$OldHash, [string]$NewHash, [string]$Label)
    if (-not (Test-Path $Path)) { throw "文件不存在: $Path" }
    if (-not $OldHash) { throw "$Label 的旧哈希为空，无法定位（$Path）" }
    $content = [System.IO.File]::ReadAllText($Path)
    if ($OldHash -eq $NewHash) {
        Write-Host "  (已是最新，跳过) $Label @ $Path"
        return
    }
    if (-not $content.Contains($OldHash)) {
        throw "在 $Path 中找不到 $Label 的旧哈希 $OldHash，可能文件结构已变化，请手动处理"
    }
    $content = $content.Replace($OldHash, $NewHash)
    $utf8NoBom = New-Object System.Text.UTF8Encoding($false)
    [System.IO.File]::WriteAllText($Path, $content, $utf8NoBom)
    Write-Host "  已更新: $Label @ $Path"
}

try {
    $solostoneDir = Find-SoloStoneDir
    $installJson = Join-Path $solostoneDir "install.json"
    $payloadJson = Join-Path $solostoneDir "app\payload.json"

    # ---- 插件 DLL ----
    $pluginPath = Resolve-Target -InstallJsonPath $installJson -ExplicitPath $DllPath -Relative $PluginRelative
    $newPlugin = (Get-FileHash $pluginPath -Algorithm SHA256).Hash.ToUpper()
    $oldData = Get-Content $installJson -Raw -Encoding UTF8 | ConvertFrom-Json
    $oldPlugin = $oldData.payload.pluginSha256

    # ---- 卡牌库 DLL ----
    $corePath = Resolve-Target -InstallJsonPath $installJson -ExplicitPath $CoreDllPath -Relative $CoreRelative
    $newCore = (Get-FileHash $corePath -Algorithm SHA256).Hash.ToUpper()
    $oldCore = $oldData.payload.files."BepInEx/plugins/SabberStoneCore.dll"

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

    Write-Host ""
    Write-Host "正在同步哈希:"
    Update-HashInFile -Path $installJson -OldHash $oldPlugin -NewHash $newPlugin -Label "plugin"
    Update-HashInFile -Path $payloadJson -OldHash $oldPlugin -NewHash $newPlugin -Label "plugin"
    Update-HashInFile -Path $installJson -OldHash $oldCore -NewHash $newCore -Label "SabberStoneCore"
    Update-HashInFile -Path $payloadJson -OldHash $oldCore -NewHash $newCore -Label "SabberStoneCore"

    Write-Host ""
    Write-Host "完成。可以启动 SoloStone 验证了。"
}
catch {
    Write-Host "错误: $_" -ForegroundColor Red
    exit 1
}
