param(
    [switch]$Restore          # 恢复 SoloStone 原版 client.config 与校验哈希
)

# 让 SoloStone 启动器接受炉石传说盒子（网易）改写的 client.config。
# 默认：把游戏目录当前 client.config 适配为启动器基准（盒子与 SoloStone 共存）。
# 仅适用于"在完整配置上追加"的改写；HDT/Firestone 整体覆盖成残缺文件，本脚本无效。
# -Restore：写回 SoloStone 原版配置与哈希。
$ErrorActionPreference = "Stop"

$cleanHash = "F505B7ECB67CC62EAA1821E9D94DF167C4703F2793210C6427E95D40A27A6FA4"
$clean = "[Config]`nVersion = 3`n`n[Localization]`nLocale = enUS`n`n[Application]`nMode = Public`n`n[Aurora]`nClientCheck = 0`nEnv.Override = 1`nEnv = 127.0.0.1`nPort = 1119`n"
$utf8NoBom = New-Object System.Text.UTF8Encoding($false)

function Backup-File {
    param([string]$Path)
    if (Test-Path -LiteralPath $Path) {
        $b = "$Path.bak.$stamp"
        Copy-Item -LiteralPath $Path -Destination $b -Force
        Write-Host "  备份: $b"
    }
}

function Set-HashInFile {
    param([string]$Path, [string]$Old, [string]$New)
    if (-not (Test-Path -LiteralPath $Path)) { throw "文件不存在: $Path" }
    if (-not $Old) { throw "旧哈希为空，无法定位: $Path" }
    if ($Old -eq $New) { Write-Host "  (已是最新) $Path"; return }
    $text = [System.IO.File]::ReadAllText($Path)
    if (-not $text.Contains($Old)) { throw "在 $Path 中找不到旧哈希 $Old，请检查配置是否被其它工具重写过" }
    [System.IO.File]::WriteAllText($Path, $text.Replace($Old, $New), $utf8NoBom)
    Write-Host "  已更新: $Path"
}

try {
    $local = $env:LOCALAPPDATA
    if (-not $local) { throw "找不到 %LOCALAPPDATA%" }
    $soloDir = Join-Path $local "SoloStone"
    $installJson = Join-Path $soloDir "install.json"
    $payloadJson = Join-Path $soloDir "app\payload.json"
    $payloadCfg = Join-Path $soloDir "app\payload\client.config"
    if (-not (Test-Path -LiteralPath $installJson)) { throw "找不到 $installJson，请先安装 SoloStone 0.6.0" }

    $data = Get-Content $installJson -Raw -Encoding UTF8 | ConvertFrom-Json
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
        Backup-File -Path $cfg
        Backup-File -Path $payloadCfg
        [System.IO.File]::WriteAllText($cfg, $clean, $utf8NoBom)
        [System.IO.File]::WriteAllText($payloadCfg, $clean, $utf8NoBom)
        $new = $cleanHash
    }
    else {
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
        Copy-Item -LiteralPath $cfg -Destination $payloadCfg -Force
    }

    Write-Host "`n同步启动器校验记录:"
    Set-HashInFile -Path $installJson -Old $recorded -New $new
    $pdata = Get-Content $payloadJson -Raw -Encoding UTF8 | ConvertFrom-Json
    $precorded = $pdata.files.'client.config'
    Set-HashInFile -Path $payloadJson -Old $precorded -New $new

    $after = (Get-Content $installJson -Raw -Encoding UTF8 | ConvertFrom-Json).payload.files.'client.config'
    $afterP = (Get-Content $payloadJson -Raw -Encoding UTF8 | ConvertFrom-Json).files.'client.config'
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
    Write-Host "错误: $_" -ForegroundColor Red
    exit 1
}
