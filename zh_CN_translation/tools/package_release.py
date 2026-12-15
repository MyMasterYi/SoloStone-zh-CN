# -*- coding: utf-8 -*-
"""把当前成品打包成自包含的 zip 发布包（解压即用，不依赖仓库目录结构）。"""
import os
import shutil
import zipfile
import hashlib
import datetime

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
STAGE = os.path.join(REPO, "发布包", "stage")
OUT_DIR = os.path.join(REPO, "发布包")
VERSION = "v1.1"
ZIP_PATH = os.path.join(OUT_DIR, "SoloStone-0.6.0-zh-CN-%s.zip" % VERSION)

DLLS = ["SoloStone.Plugin.dll", "SabberStoneCore.dll"]


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest().upper()


def main():
    if os.path.isdir(STAGE):
        shutil.rmtree(STAGE)
    os.makedirs(STAGE, exist_ok=True)

    # 两个 DLL：以游戏目录已部署版本为准（与归档 manifest 一致）
    for name in DLLS:
        src = os.path.join(REPO, name)
        shutil.copy2(src, os.path.join(STAGE, name))

    # 安装脚本：自包含，把 repo 根目录改为脚本自身目录
    ps1 = open(os.path.join(REPO, "zh_CN_translation", "install_zh.ps1"), encoding="utf-8-sig").read()
    old = "$repo = Split-Path -Parent $here"
    assert old in ps1, "install_zh.ps1 结构变化，请人工检查"
    ps1 = ps1.replace(old, "$repo = $here  # 发布包：DLL 与脚本同目录")
    open(os.path.join(STAGE, "install_zh.ps1"), "w", encoding="utf-8-sig", newline="\n").write(ps1)

    shutil.copy2(os.path.join(REPO, "zh_CN_translation", "sync_hash.ps1"),
                 os.path.join(STAGE, "sync_hash.ps1"))

    # bat 必须用 GBK(ANSI) + CRLF：cmd.exe 按系统代码页解析批处理，
    # UTF-8 中文会被误读成乱码并触发"不是内部或外部命令"报错。
    bat = """@echo off
title SoloStone 0.6.0 简体中文补丁 - 一键汉化 / 还原
echo.
echo  SoloStone 0.6.0 简体中文补丁（界面 + 卡牌库）
echo  补丁可以放在任意位置，脚本会自动找到游戏目录并安装。
echo  请确认 SoloStone 启动器和炉石客户端都已关闭。
echo.
echo   1 = 安装中文补丁（默认）
echo   2 = 还原为官方原版（英文界面；自动备份当前中文 DLL）
echo.
set /p mode=请选择 1 或 2，直接回车为 1: 
if "%mode%"=="2" goto restore
if "%mode%"=="1" goto install
goto install

:install
echo.
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0install_zh.ps1"
goto done

:restore
echo.
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0install_zh.ps1" -Restore

:done
echo.
pause
"""
    with open(os.path.join(STAGE, "一键汉化.bat"), "wb") as f:
        f.write(bat.replace("\n", "\r\n").encode("gbk"))

    plugin_hash = sha256(os.path.join(STAGE, DLLS[0]))
    core_hash = sha256(os.path.join(STAGE, DLLS[1]))
    readme = f"""# SoloStone 0.6.0 简体中文补丁 {VERSION}

自包含发布包：解压到**任意位置**后双击 `一键汉化.bat` 即可，不需要 Python、不需要仓库其它文件。

## 补丁要放在哪？

**不用解压到游戏目录。** 补丁放在任意位置都行（桌面、下载文件夹都可以）。
运行安装脚本后，它会自动读取 `%LOCALAPPDATA%\\SoloStone\\install.json` 的 `clientPath` 找到游戏目录，
把两个 DLL 复制进去并同步启动器校验哈希。

## 安装

1. 退出 SoloStone 启动器和炉石客户端。
2. 双击 `一键汉化.bat`，直接回车选 **1 安装**：自动定位游戏目录、备份现有 DLL、替换两个中文 DLL、同步校验哈希（4 处字段）。
3. 启动 SoloStone。

也可以手动把两个 DLL 覆盖到 `<clientPath>\\BepInEx\\plugins\\`（`clientPath` 见 `%LOCALAPPDATA%\\SoloStone\\install.json`），
再运行 `sync_hash.ps1` 同步哈希。**不同步哈希会报 `File check failed`。**

⚠️ 两个 DLL 必须成对替换：只换界面 DLL 的话，牌局追踪器 / 卡组统计里的卡名仍是英文。

## 可选：炉石传说盒子适配

如果同时使用**炉石传说盒子（网易）**，它会改写 `client.config` 导致启动器报
`File check failed`。按需双击 `炉石传说盒子适配/一键适配工具.bat`，让启动器接受盒子写入的配置；
不用的话则完全不需要运行。详见 `炉石传说盒子适配/README.md`。

> 注意：HDT / Firestone 会把 `client.config` 整体覆盖成残缺文件，本脚本不适用；玩 SoloStone 时请不要启动它们。

## 本版内容

- 适配 SoloStone Alpha 0.6.0 / 炉石客户端 37.2.0.258741
- 界面字符串 2574 处 / 256 方法；6 个嵌入数据资源；8333 主表 + 2389 overlay 套用官方简中译名
- 术语按炉石官方译名校准；84 套配方的说明与起手指南整段重译
- 界面补译：报告弹窗、欢迎礼物统计、职业名、段位名与升级横幅、奖励类型、新挑战者 NPC 名、事迹悬浮提示
- 全 DLL 字符串审计后补译面向玩家的方法（竞技场规则、卡组导入状态、报告预览/导出、存档启动提示等），配对键与日志保持英文；加载界面三条提示与 Exit 按钮也已中文化
- v1.0：去除右上角 `SoloStone Offline Mod` 水印；开包界面按钮 `Flip All` → `全部翻开`
- v1.1：补译金色卡牌解锁页、存档删除弹窗、自绘卡组编辑器/导航/结算、套牌编辑与写入失败、制作/分解、竞技场、开包与配方库校验等玩家可见文案；比较键、查找前缀与日志保持英文
- 新增可选的 `炉石传说盒子适配/` 目录，内含网易炉石盒子的配置适配脚本（默认不运行，不影响普通用户；不适用于 HDT / Firestone）
- 安装 / 适配脚本均带选择菜单：选 **2** 可一键还原（DLL 还原源为启动器 payload 里的官方原版；盒子适配还原 `client.config`），自动备份并同步哈希

## 校验

```
SoloStone.Plugin.dll   {plugin_hash}
SabberStoneCore.dll    {core_hash}
```

```powershell
Get-FileHash .\\SoloStone.Plugin.dll, .\\SabberStoneCore.dll -Algorithm SHA256
```

## 还原 / 回滚

双击 `一键汉化.bat`（或仓库里的 `一键汉化.bat`），选 **2** 即还原为 SoloStone 0.6.0 官方原版：
脚本从启动器 payload 取回官方 DLL（会校验 SHA-256），先把当前中文 DLL 备份为 `*.bak.zh.<时间戳>`，
再复制原版并同步哈希。随后启动器会显示英文界面；想装回中文，再次双击选 1 即可。

`炉石传说盒子适配/一键适配工具.bat` 同理：选 2 还原原版 `client.config`。
手动回滚仍可用游戏目录里的 `*.bak.<时间戳>`，改回原名后运行 `sync_hash.ps1`。

> 卡组名是购买/借用时写进存档的快照。旧存档里英文版时期买过的卡组仍显示英文名，
> 重新买一次或开新档即可，无需为了汉化专门开新存档。
"""
    open(os.path.join(STAGE, "README.md"), "w", encoding="utf-8", newline="\n").write(readme)

    sums = "SHA-256  %s\n\n%s  SoloStone.Plugin.dll\n%s  SabberStoneCore.dll\n" % (
        datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"), plugin_hash, core_hash)
    open(os.path.join(STAGE, "SHA256SUMS.txt"), "w", encoding="utf-8", newline="\n").write(sums)

    # 可选组件：炉石传说盒子适配脚本，单独放在子目录，用户按需运行
    hdt_dir = os.path.join(REPO, "炉石传说盒子适配")
    if os.path.isdir(hdt_dir):
        shutil.copytree(hdt_dir, os.path.join(STAGE, "炉石传说盒子适配"))

    os.makedirs(OUT_DIR, exist_ok=True)
    if os.path.exists(ZIP_PATH):
        os.remove(ZIP_PATH)
    with zipfile.ZipFile(ZIP_PATH, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for root, dirs, files in os.walk(STAGE):
            for f in files:
                p = os.path.join(root, f)
                z.write(p, os.path.relpath(p, STAGE))
            dirs.sort()

    print("ZIP:", ZIP_PATH)
    print("size: %.1f MB" % (os.path.getsize(ZIP_PATH) / 1024 / 1024))
    print("plugin:", plugin_hash)
    print("core:  ", core_hash)
    with zipfile.ZipFile(ZIP_PATH) as z:
        for i in z.infolist():
            print("  %-24s %8d" % (i.filename, i.file_size))


if __name__ == "__main__":
    main()
