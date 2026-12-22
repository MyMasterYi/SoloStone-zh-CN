#!/usr/bin/env python3
"""打包 SoloStone 0.8.1 中文补丁发布包 + 源码包。

用法: python3 package081.py <版本号> [--force]   # 如 v3.0
输入: 仓库暂存树(本脚本上两级) + /tmp/s081/out/ 三个中文文件(或 /tmp/official/out + /tmp/launcher081/SoloStone-zh.exe)
哈希自动注入 install_zh.ps1; prev 允许列表按文件收集 0.8.0/0.8.1 全部历史哈希（Plugin/Core/启动器各自去重）,
且排除同版本号条目(防重打污染)。打包后自检脚本哈希与 SHA256SUMS 全覆盖。
"""
import hashlib, json, os, re, shutil, sys, zipfile

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
FILES = os.path.dirname(REPO)
ZH = os.path.join(REPO, 'zh_CN_translation')
STAGE = '/tmp/s081/stage081'
HISTORY_PATH = os.path.join(ZH, 'tools', 'hash_history.json')
UPSTREAM = '0.8.1'
OFFICIAL = {
    'plugin': '64390D7ABA3DFDBD6EF84E2FA726C27DAE5BB20C8102080EFE9FA408763403F0',
    'core': '117FD9204352B26F86E048463E18A49EA3C306355A0E3486BA9A0616337FD521',
    'launcher': '08725EB1BBF028169F859D057316327EADDC866231597379E0E3AB57B96C2B48',
}

def sha256(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest().upper()

def sha256_bytes(data):
    return hashlib.sha256(data).hexdigest().upper()

PREV_UPSTREAMS = ('0.8.1', '0.8.0')
def prev_versions(history, version):
    # 按文件全历史收集：返回 0.8.0/0.8.1 全部旧版条目（新到旧），
    # 各文件哈希在 inject_hashes 里分别去重，避免某文件未变的版本被漏掉。
    return [v for v in reversed(history['versions'])
            if v.get('upstream') in PREV_UPSTREAMS and v['version'] != version]

def inject_hashes(text, plugin, core, launcher, prevs, history=None, version=None):
    def sub(pattern, repl, t, label):
        t2, cnt = re.subn(pattern, repl, t, count=1)
        if cnt != 1:
            raise SystemExit(f'哈希注入失败: {label} 命中 {cnt} 次')
        return t2
    def scalar(name, val, t):
        return sub(r'(\$' + name + r'\s*=\s*")[0-9A-Fa-f]{64}(")',
                   lambda m: m.group(1) + val + m.group(2), t, name)
    def hash_array(name, values, t):
        body = ',\n'.join(f'    "{v}"' for v in values)
        return sub(r'(\$' + name + r'\s*=\s*@\()[^)]*(\))',
                   lambda m: m.group(1) + ('\n' + body + '\n' if body else '') + m.group(2), t, name)
    t = text
    # 官方哈希(两处 $officialHash 表 + 启动器)
    t = sub(r'(plugin\s*=\s*")[0-9A-Fa-f]{64}(")', lambda m: m.group(1) + OFFICIAL['plugin'] + m.group(2), t, 'official plugin')
    t = sub(r'(SabberStoneCore\s*=\s*")[0-9A-Fa-f]{64}(")', lambda m: m.group(1) + OFFICIAL['core'] + m.group(2), t, 'official core')
    t = scalar('launcherOfficialHash', OFFICIAL['launcher'], t)
    t = scalar('zhPluginHash', plugin, t)
    t = scalar('zhCoreHash', core, t)
    t = scalar('launcherZhHash', launcher, t)
    def collect(key, current):
        out = []
        for v in prevs:
            h = v.get(key)
            if h and h != current and h not in out:
                out.append(h)
        return out
    t = hash_array('allowedOldPluginHashes', collect('plugin', plugin), t)
    t = hash_array('allowedOldCoreHashes', collect('core', core), t)
    t = hash_array('launcherPrevZhHashes', collect('launcher', launcher), t)
    return t

def spec_stats():
    spec = json.load(open(os.path.join(ZH, 'patch_spec_081.json'), encoding='utf-8'))
    method = sum(len(v) for v in spec['methodReplacements'].values())
    launcher = json.load(open(os.path.join(ZH, 'launcher_zh.json'), encoding='utf-8'))
    launcher_n = sum(len(v) for v in launcher['methodReplacements'].values())
    return method, len(spec.get('globalReplacements', {})), launcher_n

def recent_changelog(n=3):
    text = open(os.path.join(ZH, 'CHANGELOG.md'), encoding='utf-8').read()
    parts = re.split(r'(?m)^(## v[\d.]+.*)$', text)
    sections = [parts[i] + parts[i + 1] for i in range(1, len(parts) - 1, 2)]
    return '\n'.join(s.strip() for s in sections[:n])

def make_readme(version, plugin_hash, core_hash, launcher_hash):
    method_n, global_n, launcher_n = spec_stats()
    return rf"""# SoloStone 0.8.1 简体中文补丁 {version}

自包含发布包：解压到**任意位置**后双击 `一键汉化.bat` 即可，不需要 Python、不需要仓库其它文件。
完整更新日志见 `CHANGELOG.md`。
反馈 / 交流群：QQ 群 696678494

## 补丁要放在哪？

**不用解压到游戏目录。** 补丁放在任意位置都行（桌面、下载文件夹都可以）。
运行安装脚本后，它会自动读取 `%LOCALAPPDATA%\SoloStone\install.json` 的 `clientPath` 找到游戏目录，
把两个 DLL 复制进去并同步启动器校验哈希。

## 安装

1. 先把 SoloStone 更新到 **0.8.1**（本补丁只适配 0.8.1；脚本会校验版本，装错版本会直接中止）。
   从 0.8.0 更新：正常启动 SoloStone，启动器会自动更新并备份存档（存档仍为 V29），不要用 Setup 安装器覆盖旧目录。
   已装 v3.0–v3.1 汉化的也可直接运行本补丁升级；旧版汉化装到 0.8.1 会被脚本中止提示。
2. 退出 SoloStone 启动器和炉石客户端。
3. 双击 `一键汉化.bat`，直接回车选 **1 安装**：自动定位游戏目录、备份现有 DLL、替换两个中文 DLL、同步校验哈希（4 处字段），并自动汉化启动器 `SoloStone.exe`（定位 `%LOCALAPPDATA%\SoloStone\app\SoloStone.exe`，备份官方原版后替换；启动器自更新后会被官方英文版覆盖，重跑本补丁即可）。
   安装脚本还会清除替换文件的下载标记，启动时不会被 Defender
   SmartScreen 拦截（「Windows 已保护你的电脑」）。
4. 安装最后会询问作者水印（SoloStone Offline Mod）：默认显示，输入 `y` 隐藏、`n` 显示、直接回车保持不变。隐藏靠游戏目录 `BepInEx\config\solostone-hide-watermark.txt` 标记文件，删掉该文件即恢复显示，无需重装。
5. 启动 SoloStone。建议在游戏内 Options → SoloStone Options → Language 切到简体中文（需游戏副本带中文语言文件），上游自带中文与本补丁叠加覆盖最全。

也可以手动把两个 DLL 覆盖到 `<clientPath>\BepInEx\plugins\`（`clientPath` 见 `%LOCALAPPDATA%\SoloStone\install.json`），
再运行 `sync_hash.ps1` 同步哈希。**不同步哈希会报 `File check failed`。**

⚠️ 两个 DLL 必须成对替换：只换界面 DLL 的话，记牌器 / 套牌统计里的卡名仍是英文。

⚠️ 存档格式与 0.8.0 同为 V29，升级不改存档；启动器更新前仍会先备份。

## 还原

双击 `一键汉化.bat` 选 **2**：从启动器 payload 取回官方 0.8.1 原版 DLL（校验 SHA-256），
当前中文 DLL 备份为 `*.bak.zh.<时间戳>`，同步哈希，并一并还原中文启动器为官方原版。

## 可选：炉石传说盒子适配

如果同时使用**炉石传说盒子（网易）**，它会改写 `client.config` 导致启动器报
`File check failed`。按需双击 `炉石传说盒子适配/一键适配工具.bat`，让启动器接受盒子写入的配置；
不用的话则完全不需要运行。详见 `炉石传说盒子适配/README.md`。

> 注意：HDT / Firestone 会把 `client.config` 整体覆盖成残缺文件，本脚本不适用；玩 SoloStone 时请不要启动它们。

## 本版内容

- 适配 SoloStone Alpha 0.8.1（合作模式手牌重叠修复、达拉然英雄技能解锁、
  商店补齐 52 个英雄皮肤；含 0.8.0 全部汉化内容）
- 界面字符串 {method_n} 处方法级替换 + {global_n} 条全局替换；13 个嵌入数据资源
- 启动器汉化：SoloStone.exe 界面与报错文案 {launcher_n} 处替换，底部说明的 QQ 群号可点击跳转
- 数据：141 套配方（名称/说明/起手指南）、598 个商店商品描述、
  71 套狂野 NPC 卡组名、新冒险章节名
- 卡牌库：8333 主表 + 9126 overlay，套用官方简中译名（主表 8 张调试卡保留英文）
- 已知保留英文：NPC BattleTag、内部键/ID/存档键、日志、生成/校验配对键；
  旧存档中英文版时期买过的套牌名是存档快照，仍显示英文（重新购买或新存档为中文）

## 最近更新

{recent_changelog(3)}

## SHA-256

- SoloStone.Plugin.dll（中文版）: `{plugin_hash}`
- SabberStoneCore.dll（中文版）: `{core_hash}`
- SoloStone.exe（中文启动器）: `{launcher_hash}`
- SoloStone.exe（官方 0.8.1）: `{OFFICIAL['launcher']}`
- SoloStone.Plugin.dll（官方 0.8.1）: `{OFFICIAL['plugin']}`
- SabberStoneCore.dll（官方 0.8.1）: `{OFFICIAL['core']}`

包内全部文件的哈希见 `SHA256SUMS.txt`。
"""

def make_rebuild_readme(version):
    return rf"""# SoloStone 0.8.1 汉化源码包 {version} — 重建说明

## 官方文件来源（只提取，不运行官方程序）

- Plugin / Core：上游 Release 的 `SoloStone-linux-0.8.1.tar.gz` 内
  `SoloStone-linux-0.8.1/payload/BepInEx/plugins/` 两个 DLL
  <https://github.com/KeyStarr/SoloStone/releases/download/v0.8.1/SoloStone-linux-0.8.1.tar.gz>
- 启动器：`SoloStone-0.8.1.zip` 根目录 `SoloStone.exe`
  <https://github.com/KeyStarr/SoloStone/releases/download/v0.8.1/SoloStone-0.8.1.zip>

期望 SHA-256（不一致说明上游换包或下载损坏，不要继续）：

- SoloStone.Plugin.dll（官方）: `{OFFICIAL['plugin']}`
- SabberStoneCore.dll（官方）: `{OFFICIAL['core']}`
- SoloStone.exe（官方）: `{OFFICIAL['launcher']}`

## 一键重建

在源码包根目录运行：

```bash
bash tools081/build081.sh
```

它依次：下载并校验官方文件 → 轻量 .NET 工具链（`setup-toolchain.sh`）→ 编译
`zh_CN_translation/patch_tool/Program.cs` → 编译 `tools081/stubs/` 三个桩程序集
（Cecil 写回解析外部常量类型用，不进发布包）→ Plugin 六步流水线
patch → classzh → zhcap → zhret → zhcall → zhmark → Core 替换 facts 资源 →
启动器 patch → zhlink（QQ 群号链接）→ 全部 verify（逐方法 IL 比对）。

产物在 `/tmp/official/out/` 与 `/tmp/launcher081/SoloStone-zh.exe`。
打包：`python3 tools081/package081.py <版本号>`（哈希自动注入安装脚本，
prev 允许列表由 `hash_history.json` 同 upstream 滚动生成，打包后自检）。

## 目录

- `zh_CN_translation/`：patch_spec_081.json（界面替换规格）、launcher_zh.json、
  data_081/（商店/NPC/冒险/facts 数据）、patch_tool/、安装与同步脚本
- `tools081/`：build081.sh、package081.py、setup-toolchain.sh、stubs/、迁移工具
- `CHANGELOG.md`：完整更新日志
"""

BAT = """@echo off
chcp 936 >nul
title SoloStone 0.8.1 简体中文补丁 - 一键汉化 / 还原
echo.
echo  SoloStone 0.8.1 简体中文补丁（界面 + 卡牌库）
echo  补丁可以放在任意位置，脚本会自动找到游戏目录并安装。
echo  请确认 SoloStone 启动器和炉石客户端都已关闭。
echo  反馈 / 交流群：QQ 群 696678494
echo.
echo   1 = 安装中文补丁（默认）
echo   2 = 还原为官方原版（英文界面；自动备份当前中文 DLL）
echo.

:ask
set /p mode=请选择 1 或 2，直接回车为 1:
if "%mode%"=="" goto install
if "%mode%"=="1" goto install
if "%mode%"=="2" goto restore
echo 输入无效，请输入 1 或 2。
goto ask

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

def self_check(zip_path):
    with zipfile.ZipFile(zip_path) as z:
        names = z.namelist()
        script = z.read('install_zh.ps1').decode('utf-8-sig')
        def script_hash(pat, label):
            m = re.search(pat, script)
            if not m:
                raise SystemExit(f'自检失败: 脚本里找不到 {label}')
            return m.group(1).upper()
        expect = {
            'SoloStone.Plugin.dll': script_hash(r'\$zhPluginHash\s*=\s*"([0-9A-Fa-f]{64})"', 'zhPluginHash'),
            'SabberStoneCore.dll': script_hash(r'\$zhCoreHash\s*=\s*"([0-9A-Fa-f]{64})"', 'zhCoreHash'),
            'SoloStone.exe': script_hash(r'\$launcherZhHash\s*=\s*"([0-9A-Fa-f]{64})"', 'launcherZhHash'),
        }
        for fn, h in expect.items():
            if sha256_bytes(z.read(fn)) != h:
                raise SystemExit(f'自检失败: {fn} 脚本哈希与包内实际不一致')
        sums = {}
        for line in z.read('SHA256SUMS.txt').decode('utf-8').splitlines():
            if line.strip():
                h, fn = line.split(None, 1); sums[fn.strip()] = h.upper()
        missing = [n for n in names if n != 'SHA256SUMS.txt' and n not in sums]
        if missing:
            raise SystemExit(f'自检失败: SHA256SUMS 未覆盖 {missing}')
        for fn, h in sums.items():
            if sha256_bytes(z.read(fn)) != h:
                raise SystemExit(f'自检失败: SHA256SUMS 中 {fn} 哈希不一致')
    print('自检通过: 脚本哈希与包内文件一致，SHA256SUMS 全覆盖')

def find_built():
    for plugin, core, launcher in [
        ('/tmp/s081/out/SoloStone.Plugin.dll', '/tmp/s081/out/SabberStoneCore.dll', '/tmp/s081/out/SoloStone.exe'),
        ('/tmp/official/out/SoloStone.Plugin.dll', '/tmp/official/out/SabberStoneCore.dll', '/tmp/launcher081/SoloStone-zh.exe'),
    ]:
        if all(os.path.exists(p) for p in (plugin, core, launcher)):
            return plugin, core, launcher
    raise SystemExit('找不到构建产物，先运行 build081.sh')

def main(argv):
    force = '--force' in argv
    args = [a for a in argv if not a.startswith('--')]
    if not args:
        print(__doc__); return 2
    version = args[0]
    if not re.fullmatch(r'v\d+\.\d+(\.\d+)?', version):
        raise SystemExit(f'版本号格式应为 vX.Y 或 vX.Y.Z，收到 {version}')
    zip_path = os.path.join(FILES, f'SoloStone-0.8.1-zh-CN-{version}.zip')
    src_zip = os.path.join(FILES, f'SoloStone-0.8.1-zh-CN-{version}-source.zip')
    if (os.path.exists(zip_path) or os.path.exists(src_zip)) and not force:
        raise SystemExit(f'{version} 的包已存在，拒绝覆盖（确认要重打加 --force）')
    history = json.load(open(HISTORY_PATH, encoding='utf-8'))
    plugin_src, core_src, launcher_src = find_built()
    if os.path.isdir(STAGE):
        shutil.rmtree(STAGE)
    os.makedirs(STAGE)
    shutil.copy2(plugin_src, os.path.join(STAGE, 'SoloStone.Plugin.dll'))
    shutil.copy2(core_src, os.path.join(STAGE, 'SabberStoneCore.dll'))
    shutil.copy2(launcher_src, os.path.join(STAGE, 'SoloStone.exe'))
    shutil.copy2(os.path.join(ZH, 'sync_hash.ps1'), os.path.join(STAGE, 'sync_hash.ps1'))
    shutil.copytree(os.path.join(REPO, '炉石传说盒子适配'), os.path.join(STAGE, '炉石传说盒子适配'))
    shutil.copy2(os.path.join(ZH, 'CHANGELOG.md'), os.path.join(STAGE, 'CHANGELOG.md'))
    plugin_hash = sha256(os.path.join(STAGE, 'SoloStone.Plugin.dll'))
    core_hash = sha256(os.path.join(STAGE, 'SabberStoneCore.dll'))
    launcher_hash = sha256(os.path.join(STAGE, 'SoloStone.exe'))
    prevs = prev_versions(history, version)
    script = open(os.path.join(ZH, 'install_zh.ps1'), encoding='utf-8-sig').read()
    script = inject_hashes(script, plugin_hash, core_hash, launcher_hash, prevs, history, version)
    with open(os.path.join(STAGE, 'install_zh.ps1'), 'w', encoding='utf-8-sig', newline='\r\n') as f:
        f.write(script.replace('\r\n', '\n'))
    with open(os.path.join(STAGE, '一键汉化.bat'), 'wb') as f:
        f.write(BAT.replace('\n', '\r\n').encode('gbk'))
    with open(os.path.join(STAGE, 'README.md'), 'w', encoding='utf-8', newline='\n') as f:
        f.write(make_readme(version, plugin_hash, core_hash, launcher_hash))
    lines = []
    for root, dirs, files in os.walk(STAGE):
        for fn in sorted(files):
            full = os.path.join(root, fn)
            rel = os.path.relpath(full, STAGE).replace(os.sep, '/')
            lines.append(f'{sha256(full)}  {rel}')
    with open(os.path.join(STAGE, 'SHA256SUMS.txt'), 'w', encoding='utf-8', newline='\n') as f:
        f.write('\n'.join(sorted(lines, key=lambda s: s.split(None, 1)[1])) + '\n')
    with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for root, dirs, files in os.walk(STAGE):
            for fn in files:
                full = os.path.join(root, fn)
                z.write(full, os.path.relpath(full, STAGE))
    print('release zip', zip_path, os.path.getsize(zip_path), sha256(zip_path))
    self_check(zip_path)
    # 先记 hash_history 再打源码包，源码包内的记录包含本版
    history['official'] = OFFICIAL
    history['versions'] = [v for v in history['versions'] if v['version'] != version]
    history['versions'].append({'version': version, 'upstream': UPSTREAM,
                                 'plugin': plugin_hash, 'core': core_hash, 'launcher': launcher_hash})
    with open(HISTORY_PATH, 'w', encoding='utf-8') as f:
        json.dump(history, f, ensure_ascii=False, indent=2); f.write('\n')
    with zipfile.ZipFile(src_zip, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        z.write(os.path.join(ZH, 'patch_spec_081.json'), 'zh_CN_translation/patch_spec_081.json')
        z.write(os.path.join(ZH, 'launcher_zh.json'), 'zh_CN_translation/launcher_zh.json')
        z.write(os.path.join(ZH, 'patch_tool', 'Program.cs'), 'zh_CN_translation/patch_tool/Program.cs')
        z.write(os.path.join(ZH, 'install_zh.ps1'), 'zh_CN_translation/install_zh.ps1')
        z.write(os.path.join(ZH, 'sync_hash.ps1'), 'zh_CN_translation/sync_hash.ps1')
        for root, dirs, files in os.walk(os.path.join(ZH, 'data_081')):
            for fn in files:
                full = os.path.join(root, fn)
                z.write(full, 'zh_CN_translation/data_081/' + os.path.relpath(full, os.path.join(ZH, 'data_081')))
        for fn in ['align081.py', 'merge_data081.py',
                   'package081.py', 'setup-toolchain.sh', 'build081.sh']:
            z.write(os.path.join(ZH, 'tools', fn), 'tools081/' + fn)
        for fn in sorted(os.listdir(os.path.join(ZH, 'tools', 'stubs'))):
            z.write(os.path.join(ZH, 'tools', 'stubs', fn), 'tools081/stubs/' + fn)
        z.write(HISTORY_PATH, 'tools081/hash_history.json')
        z.write(os.path.join(ZH, 'CHANGELOG.md'), 'CHANGELOG.md')
        for vlog in ['/tmp/s081/verify-plugin.log', '/tmp/s081/verify-core.log', '/tmp/s081/verify-launcher.log']:
            if os.path.exists(vlog):
                z.write(vlog, f'verify-{version}-' + os.path.basename(vlog).replace('verify-', ''))
        z.writestr('README-0.8.1.md', make_rebuild_readme(version))
    print('source zip', src_zip, os.path.getsize(src_zip), sha256(src_zip))
    print(f'hash_history.json 已记录 {version}，prev 链 {[v["version"] for v in prevs]}')
    return 0

if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
