param(
    [switch]$Restore          # 恢复 SoloStone 原版 client.config 与校验哈希
)

# 让 SoloStone 启动器接受炉石传说盒子（网易）改写的 client.config。
# 默认：把游戏目录当前 client.config 适配为启动器基准（盒子与 SoloStone 共存）。
# 仅适用于"在完整配置上追加"的改写；HDT/Firestone 整体覆盖成残缺文件，本脚本无效。
# -Restore：写回 SoloStone 原版配置与哈希（保留现有 Locale 行）。
# 反馈 / 交流群：QQ 群 696678494
# 适配前校验必需项（Env/Port/ClientCheck/Version），残缺或被改成远程地址的配置直接中止，
# 避免把启动器校验基准改成会破坏离线保护的配置。
$ErrorActionPreference = "Stop"

$cleanHash = "F505B7ECB67CC62EAA1821E9D94DF167C4703F2793210C6427E95D40A27A6FA4"
$clean = "[Config]`nVersion = 3`n`n[Localization]`nLocale = enUS`n`n[Application]`nMode = Public`n`n[Aurora]`nClientCheck = 0`nEnv.Override = 1`nEnv = 127.0.0.1`nPort = 1119`n"
$utf8NoBom = New-Object System.Text.UTF8Encoding($false)

$script:backupsMade = @()
function Backup-File {
    param([string]$Path)
    if (Test-Path -LiteralPath $Path) {
        $b = "$Path.bak.$stamp"
        Copy-Item -LiteralPath $Path -Destination $b -Force
        $script:backupsMade += [pscustomobject]@{ Path = $Path; Bak = $b }
        Write-Host "  备份: $b"
    }
}

function Get-ConfigValue {
    param([string]$Text, [string]$Key)
    $m = [regex]::Match($Text, "(?m)^\s*" + [regex]::Escape($Key) + "\s*=\s*(.+?)\s*$")
    if ($m.Success) { return $m.Groups[1].Value }
    return $null
}

# 必需项校验：缺失或不符说明配置被覆盖式改写（HDT/Firestone）或指向远程地址
function Assert-ClientConfig {
    param([string]$Path)
    $text = [System.IO.File]::ReadAllText($Path)
    $problems = @()
    $env = Get-ConfigValue -Text $text -Key "Env"
    if ($env -ne "127.0.0.1") { $problems += "Env 应为 127.0.0.1，实际为 '$env'" }
    $port = Get-ConfigValue -Text $text -Key "Port"
    if ($port -ne "1119") { $problems += "Port 应为 1119，实际为 '$port'" }
    $check = Get-ConfigValue -Text $text -Key "ClientCheck"
    if ($check -ne "0") { $problems += "ClientCheck 应为 0，实际为 '$check'" }
    if (-not (Get-ConfigValue -Text $text -Key "Version")) { $problems += "缺少 Version 项" }
    if ($problems.Count -gt 0) {
        throw ("client.config 校验不通过，已中止（未修改任何文件）：`n  - " + ($problems -join "`n  - ") +
               "`n若是 HDT/Firestone 覆盖成的残缺配置，本脚本不适用；请先用启动器修复/更新客户端副本。")
    }
    return $text
}

function Get-TextHash {
    param([string]$Text)
    $sha = [System.Security.Cryptography.SHA256]::Create()
    try {
        $bytes = $sha.ComputeHash($utf8NoBom.GetBytes($Text))
        return ([System.BitConverter]::ToString($bytes) -replace '-', '')
    } finally { $sha.Dispose() }
}

function Set-HashInFile {
    param([string]$Path, [string]$Old, [string]$New)
    if (-not (Test-Path -LiteralPath $Path)) { throw "文件不存在: $Path" }
    if (-not $Old) { throw "旧哈希为空，无法定位: $Path" }
    if ($Old -ieq $New) { Write-Host "  (已是最新) $Path"; return }
    $text = [System.IO.File]::ReadAllText($Path)
    if (-not [regex]::IsMatch($text, [regex]::Escape($Old), "IgnoreCase")) { throw "在 $Path 中找不到旧哈希 $Old，请检查配置是否被其它工具重写过" }
    [System.IO.File]::WriteAllText($Path, [regex]::Replace($text, [regex]::Escape($Old), $New, "IgnoreCase"), $utf8NoBom)
    Write-Host "  已更新: $Path"
}

try {
    $local = $env:LOCALAPPDATA
    if (-not $local) { throw "找不到 %LOCALAPPDATA%" }
    $soloDir = Join-Path $local "SoloStone"
    $installJson = Join-Path $soloDir "install.json"
    $payloadJson = Join-Path $soloDir "app\payload.json"
    $payloadCfg = Join-Path $soloDir "app\payload\client.config"
    if (-not (Test-Path -LiteralPath $installJson)) { throw "找不到 $installJson，请先安装 SoloStone 0.7.0" }

    $data = Get-Content -LiteralPath $installJson -Raw -Encoding UTF8 | ConvertFrom-Json
    if (-not $data.clientPath) { throw "install.json 里没有 clientPath" }
    $cfg = Join-Path $data.clientPath "client.config"
    if (-not (Test-Path -LiteralPath $cfg)) { throw "找不到游戏配置文件: $cfg" }

    $stamp = Get-Date -Format "yyyyMMdd-HHmmss"
    $recorded = $data.payload.files.'client.config'
    $current = (Get-FileHash -LiteralPath $cfg -Algorithm SHA256).Hash.ToUpper()

    Write-Host "游戏配置: $cfg"
    Write-Host "  当前哈希: $current"
    Write-Host "  记录哈希: $recorded"

    if ($Restore) {
        Write-Host "`n恢复为 SoloStone 原版 client.config ..."
        # 保留现有 Locale（中文用户不打回 enUS），哈希按实际写入内容计算
        $curText = [System.IO.File]::ReadAllText($cfg)
        $locale = Get-ConfigValue -Text $curText -Key "Locale"
        $cleanText = $clean
        if ($locale -and $locale -ne "enUS") {
            $cleanText = $clean -replace "Locale = enUS", "Locale = $locale"
            Write-Host "  保留现有 Locale = $locale"
        }
        Backup-File -Path $cfg
        Backup-File -Path $payloadCfg
        Backup-File -Path $installJson
        Backup-File -Path $payloadJson
        [System.IO.File]::WriteAllText($cfg, $cleanText, $utf8NoBom)
        [System.IO.File]::WriteAllText($payloadCfg, $cleanText, $utf8NoBom)
        $new = Get-TextHash -Text $cleanText
    }
    else {
        Assert-ClientConfig -Path $cfg | Out-Null
        $new = $current
        $payloadHash = if (Test-Path -LiteralPath $payloadCfg) { (Get-FileHash -LiteralPath $payloadCfg -Algorithm SHA256).Hash.ToUpper() } else { "" }
        if ($recorded -eq $new -and $payloadHash -eq $new) {
            Write-Host "`n已经是适配状态，无需修改。"
            exit 0
        }
        Write-Host "`n适配当前配置 ..."
        Backup-File -Path $installJson
        Backup-File -Path $payloadJson
        Backup-File -Path $payloadCfg
        Backup-File -Path $cfg
        Copy-Item -LiteralPath $cfg -Destination $payloadCfg -Force
    }

    Write-Host "`n同步启动器校验记录:"
    Set-HashInFile -Path $installJson -Old $recorded -New $new
    $pdata = Get-Content -LiteralPath $payloadJson -Raw -Encoding UTF8 | ConvertFrom-Json
    $precorded = $pdata.files.'client.config'
    Set-HashInFile -Path $payloadJson -Old $precorded -New $new

    $after = (Get-Content -LiteralPath $installJson -Raw -Encoding UTF8 | ConvertFrom-Json).payload.files.'client.config'
    $afterP = (Get-Content -LiteralPath $payloadJson -Raw -Encoding UTF8 | ConvertFrom-Json).files.'client.config'
    $actual = (Get-FileHash -LiteralPath $cfg -Algorithm SHA256).Hash.ToUpper()
    if ($after -ne $actual -or $afterP -ne $actual) {
        throw "校验失败：install.json=$after，app/payload.json=$afterP，实际=$actual"
    }
    Write-Host "`n完成。client.config 校验哈希 = $actual"
    if (-not $Restore) {
        Write-Host "以后炉石传说盒子每次写入不同内容时，重新运行本脚本即可。"
    }
}
catch {
    if ($script:backupsMade -and $script:backupsMade.Count -gt 0) {
        Write-Host "操作失败，正在还原备份 ..." -ForegroundColor Yellow
        foreach ($b in $script:backupsMade) {
            if (Test-Path -LiteralPath $b.Bak) { Copy-Item -LiteralPath $b.Bak -Destination $b.Path -Force }
        }
        Write-Host "已还原为操作前状态，可修正问题后重跑。" -ForegroundColor Yellow
    }
    Write-Host "错误: $_" -ForegroundColor Red
    exit 1
}
