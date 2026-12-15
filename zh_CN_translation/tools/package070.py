#!/usr/bin/env python3
"""打包 SoloStone 0.7.0 中文补丁发布包 + 源码包到 goal files/。

用法:
  python3 package070.py <版本号> [--force]   # 如 v2.11；打包并把本版哈希记入 hash_history.json
  python3 package070.py --check             # 只校验逻辑/输入，不写 zip、不改 history

哈希不再手抄：打包时计算包内 DLL/启动器实际哈希，正则注入 staged install_zh.ps1 的
zhHash/launcherZhHash；prev 允许列表从 hash_history.json 最近 3 个不同 plugin 哈希生成。
打包后自检 zip 内脚本哈希与文件实际哈希、SHA256SUMS 全覆盖，不一致直接报错。
"""
import hashlib, io, json, os, re, shutil, sys, zipfile

GOAL = os.path.expanduser('~/workspace/goals/solostone')
HIDDEN = os.path.join(GOAL, 'hidden_files')
FILES = os.path.join(GOAL, 'files')
STAGE = '/tmp/official/stage070'
HISTORY_PATH = os.path.join(HIDDEN, 'hash_history.json')
OFFICIAL = {
    'plugin': 'AFC1E55089857594E43622F069419BD0DA544AA5BE3EE65F16454BC57FF6E172',
    'core': '1519AD413A7F3AF8755679F6BAD5A0FB5A991E085C5131E0C478F8A604BBF57C',
    'launcher': 'F73EC30E4C8396D5195F2AD9A1B0A4948F1EC16E37D57449B140200317E726C5',
}

def sha256_bytes(data):
    return hashlib.sha256(data).hexdigest().upper()

def sha256(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest().upper()

def load_history():
    with open(HISTORY_PATH, encoding='utf-8') as f:
        return json.load(f)

def prev_hashes(history, current_plugin, n=3):
    """最近 n 个与本版不同的 plugin 哈希（新->旧），附带对应 core/launcher。"""
    out, seen = [], {current_plugin}
    for v in reversed(history['versions']):
        if v['plugin'] in seen:
            continue
        seen.add(v['plugin'])
        out.append(v)
        if len(out) == n:
            break
    return out

def inject_hashes(script_text, plugin, core, launcher, prevs):
    """把实际哈希注入 install 脚本（脚本组新结构：$zhPluginHash/$zhCoreHash 标量 +
    $allowedOldPluginHashes / $launcherPrevZhHashes 数组）。优先占位符，其次正则替换；
    每处必须恰好命中 1 次，否则报错（脚本结构变了要人工确认）。"""
    def sub(pattern, repl, text, label):
        text2, cnt = re.subn(pattern, repl, text, count=1)
        if cnt != 1:
            raise SystemExit(f'哈希注入失败: {label} 命中 {cnt} 次（脚本结构变了？）')
        return text2

    def scalar(name, val, text):
        return sub(r'(\$' + name + r'\s*=\s*")[0-9A-Fa-f]{64}(")',
                   lambda m: m.group(1) + val + m.group(2), text, name)

    def hash_array(name, values, text):
        body = ',\n'.join(f'    "{v}"' for v in values)
        return sub(r'(\$' + name + r'\s*=\s*@\()[^)]*(\))',
                   lambda m: m.group(1) + '\n' + body + '\n' + m.group(2), text, name)

    t = script_text
    for ph, val in [('__ZH_PLUGIN_HASH__', plugin), ('__ZH_CORE_HASH__', core),
                    ('__ZH_LAUNCHER_HASH__', launcher)]:
        t = t.replace(ph, val)
    if '__ZH_' in t:
        raise SystemExit('哈希注入失败: 残留未替换占位符')
    if '__ZH_PLUGIN_HASH__' not in script_text:
        t = scalar('zhPluginHash', plugin, t)
        t = scalar('zhCoreHash', core, t)
        t = hash_array('allowedOldPluginHashes', [v['plugin'] for v in prevs], t)
        t = scalar('launcherZhHash', launcher, t)
        prev_launchers = []
        for v in prevs:
            lh = v.get('launcher')
            if lh and lh != launcher and lh not in prev_launchers:
                prev_launchers.append(lh)
        if prev_launchers and '$launcherPrevZhHashes' in t:
            t = hash_array('launcherPrevZhHashes', prev_launchers, t)
    return t

def spec_stats():
    """界面字符串统计：优先 /tmp 构建现场，缺失时从 files/ 或 archive/ 的源码包读。"""
    candidates = ['/tmp/official/patch_spec_070.json']
    for d in (FILES, os.path.join(HIDDEN, 'archive')):
        if os.path.isdir(d):
            candidates += [os.path.join(d, f) for f in sorted(os.listdir(d), reverse=True)
                           if f.endswith('-source.zip')]
    for c in candidates:
        try:
            if c.endswith('.json'):
                spec = json.load(open(c, encoding='utf-8'))
            else:
                with zipfile.ZipFile(c) as z:
                    spec = json.load(io.TextIOWrapper(
                        z.open('zh_CN_translation/patch_spec_070.json'), encoding='utf-8'))
            method = sum(len(v) for v in spec['methodReplacements'].values())
            return method, len(spec.get('globalReplacements', {}))
        except Exception:
            continue
    raise SystemExit('找不到 patch_spec_070.json（/tmp 与源码包都没有）')

def recent_changelog(n=3):
    text = open(os.path.join(HIDDEN, 'CHANGELOG.md'), encoding='utf-8').read()
    parts = re.split(r'(?m)^(## v[\d.]+.*)$', text)
    sections = [parts[i] + parts[i + 1] for i in range(1, len(parts) - 1, 2)]
    return '\n'.join(s.strip() for s in sections[:n])

def make_readme(version, plugin_hash, core_hash, launcher_hash):
    method_n, global_n = spec_stats()
    return rf"""# SoloStone 0.7.0 简体中文补丁 {version}

自包含发布包：解压到**任意位置**后双击 `一键汉化.bat` 即可，不需要 Python、不需要仓库其它文件。
完整更新日志见 `CHANGELOG.md`。
反馈 / 交流群：QQ 群 696678494

## 补丁要放在哪？

**不用解压到游戏目录。** 补丁放在任意位置都行（桌面、下载文件夹都可以）。
运行安装脚本后，它会自动读取 `%LOCALAPPDATA%\SoloStone\install.json` 的 `clientPath` 找到游戏目录，
把两个 DLL 复制进去并同步启动器校验哈希。

## 安装

1. 先把 SoloStone 更新到 **0.7.0**（本补丁只适配 0.7.0；脚本会校验版本，装错版本会直接中止）。
2. 退出 SoloStone 启动器和炉石客户端。
3. 双击 `一键汉化.bat`，直接回车选 **1 安装**：自动定位游戏目录、备份现有 DLL、替换两个中文 DLL、同步校验哈希（4 处字段），并自动汉化启动器 `SoloStone.exe`（定位 `%LOCALAPPDATA%\SoloStone\app\SoloStone.exe`，备份官方原版后替换；启动器自更新后会被官方英文版覆盖，重跑本补丁即可）。
4. 安装最后会询问作者水印（SoloStone Offline Mod）：默认显示，输入 `y` 隐藏、`n` 显示、直接回车保持不变。隐藏靠游戏目录 `BepInEx\config\solostone-hide-watermark.txt` 标记文件，删掉该文件即恢复显示，无需重装。
5. 启动 SoloStone。建议在游戏内 Options → SoloStone Options → Language 切到简体中文（需游戏副本带中文语言文件），上游自带中文与本补丁叠加覆盖最全。

也可以手动把两个 DLL 覆盖到 `<clientPath>\BepInEx\plugins\`（`clientPath` 见 `%LOCALAPPDATA%\SoloStone\install.json`），
再运行 `sync_hash.ps1` 同步哈希。**不同步哈希会报 `File check failed`。**

⚠️ 两个 DLL 必须成对替换：只换界面 DLL 的话，记牌器 / 套牌统计里的卡名仍是英文。

⚠️ 从 0.6.0 更新到 0.7.0 时启动器会备份存档；在 0.7.0 打开存档会把存档升级到 V22，
若之后想回 0.6.0 使用该存档，需恢复更新前备份。

## 还原

双击 `一键汉化.bat` 选 **2**：从启动器 payload 取回官方 0.7.0 原版 DLL（校验 SHA-256），
当前中文 DLL 备份为 `*.bak.zh.<时间戳>`，同步哈希，并一并还原中文启动器为官方原版。

## 可选：炉石传说盒子适配

如果同时使用**炉石传说盒子（网易）**，它会改写 `client.config` 导致启动器报
`File check failed`。按需双击 `炉石传说盒子适配/一键适配工具.bat`，让启动器接受盒子写入的配置；
不用的话则完全不需要运行。详见 `炉石传说盒子适配/README.md`。

> 注意：HDT / Firestone 会把 `client.config` 整体覆盖成残缺文件，本脚本不适用；玩 SoloStone 时请不要启动它们。

## 本版内容

- 适配 SoloStone Alpha 0.7.0（狂野模式、普通/经典/地下竞技场、女巫森林怪物狩猎）
- 界面字符串 {method_n} 处方法级替换 + {global_n} 条全局替换；7 个嵌入数据资源
- 启动器汉化：SoloStone.exe 界面与报错文案 801 处替换
- 数据：37 套狂野配方（名称/说明/起手指南）、75 个狂野商店商品描述、51 套狂野 NPC 卡组名
- 卡牌库：8333 主表（8325 套用官方简中译名）+ 8181 overlay（全部套用官方简中译名）
- 已知保留英文：NPC BattleTag、内部键/ID/存档键、日志、生成/校验配对键；
  旧存档中英文版时期买过的套牌名是存档快照，仍显示英文（重新购买或新存档为中文）

## 最近更新

{recent_changelog(3)}

## SHA-256

- SoloStone.Plugin.dll（中文版）: `{plugin_hash}`
- SabberStoneCore.dll（中文版）: `{core_hash}`
- SoloStone.exe（中文启动器）: `{launcher_hash}`
- SoloStone.exe（官方 0.7.0）: `{OFFICIAL['launcher']}`
- SoloStone.Plugin.dll（官方 0.7.0）: `{OFFICIAL['plugin']}`
- SabberStoneCore.dll（官方 0.7.0）: `{OFFICIAL['core']}`

包内全部文件的哈希见 `SHA256SUMS.txt`。
"""

def make_rebuild_readme(version):
    return rf"""# SoloStone 0.7.0 汉化源码包 {version} — 重建说明

## 官方文件来源（只提取，不运行官方程序）

- Plugin / Core：上游 Release 的 `SoloStone-linux-0.7.0.tar.gz` 内
  `SoloStone-linux-0.7.0/payload/BepInEx/plugins/` 两个 DLL
  <https://github.com/KeyStarr/SoloStone/releases/download/v0.7.0/SoloStone-linux-0.7.0.tar.gz>
- 启动器：`SoloStone-0.7.0.zip` 根目录 `SoloStone.exe`
  <https://github.com/KeyStarr/SoloStone/releases/download/v0.7.0/SoloStone-0.7.0.zip>

期望 SHA-256（不一致说明上游换包或下载损坏，不要继续）：

- SoloStone.Plugin.dll（官方）: `{OFFICIAL['plugin']}`
- SabberStoneCore.dll（官方）: `{OFFICIAL['core']}`
- SoloStone.exe（官方）: `{OFFICIAL['launcher']}`

## 一键重建

在源码包根目录运行：

```bash
bash tools070/build070.sh
```

它依次：下载并校验官方文件 → 轻量 .NET 工具链（`setup-toolchain.sh`）→ 编译
`zh_CN_translation/patch_tool/Program.cs` → 编译 `tools070/stubs/` 三个桩程序集
（Cecil 写回解析外部常量类型用，不进发布包）→ Plugin 六步流水线
patch → classzh → zhcap → zhret → zhcall → zhmark → Core 替换 facts 资源 →
启动器 patch → 全部 verify。

产物在 `/tmp/official/out/` 与 `/tmp/launcher/SoloStone-zh.exe`。
打包：`python3 tools070/package070.py <版本号>`（哈希自动注入安装脚本，
prev 允许列表由 `hash_history.json` 滚动生成，打包后自检）。

## 目录

- `zh_CN_translation/`：patch_spec_070.json（界面替换规格）、launcher_zh.json、
  data_070/（商店/NPC/facts 数据）、patch_tool/、安装与同步脚本
- `tools070/`：build070.sh、package070.py、setup-toolchain.sh、stubs/、迁移工具
- `CHANGELOG.md`：完整更新日志
"""

BAT = """@echo off
chcp 936 >nul
title SoloStone 0.7.0 简体中文补丁 - 一键汉化 / 还原
echo.
echo  SoloStone 0.7.0 简体中文补丁（界面 + 卡牌库）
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
    """解开发布包校验：脚本内哈希 == 包内文件实际哈希；SHA256SUMS 覆盖全部文件且一致。"""
    with zipfile.ZipFile(zip_path) as z:
        names = z.namelist()
        script = z.read('install_zh.ps1').decode('utf-8-sig')
        def script_hash(pat, label):
            m = re.search(pat, script)
            if not m:
                raise SystemExit(f'自检失败: 脚本里找不到 {label}')
            return m.group(1).upper()
        expect = {
            'SoloStone.Plugin.dll': script_hash(
                r'\$zhPluginHash\s*=\s*"([0-9A-Fa-f]{64})"', 'zhPluginHash'),
            'SabberStoneCore.dll': script_hash(
                r'\$zhCoreHash\s*=\s*"([0-9A-Fa-f]{64})"', 'zhCoreHash'),
            'SoloStone.exe': script_hash(
                r'\$launcherZhHash\s*=\s*"([0-9A-Fa-f]{64})"', 'launcherZhHash'),
        }
        for fn, h in expect.items():
            actual = sha256_bytes(z.read(fn))
            if actual != h:
                raise SystemExit(f'自检失败: {fn} 脚本哈希 {h} != 包内实际 {actual}')
        sums = {}
        for line in z.read('SHA256SUMS.txt').decode('utf-8').splitlines():
            if line.strip():
                h, fn = line.split(None, 1)
                sums[fn.strip()] = h.upper()
        missing = [n for n in names if n != 'SHA256SUMS.txt' and n not in sums]
        if missing:
            raise SystemExit(f'自检失败: SHA256SUMS 未覆盖 {missing}')
        for fn, h in sums.items():
            if sha256_bytes(z.read(fn)) != h:
                raise SystemExit(f'自检失败: SHA256SUMS 中 {fn} 哈希不一致')
    print('自检通过: 脚本哈希与包内文件一致，SHA256SUMS 全覆盖')

def main(argv):
    check_only = '--check' in argv
    force = '--force' in argv
    args = [a for a in argv if not a.startswith('--')]
    history = load_history()
    if check_only:
        # 校验注入逻辑与输入齐备，不写任何产物
        script = open(os.path.join(HIDDEN, 'install_zh_070.ps1'), encoding='utf-8-sig').read()
        fake = 'A' * 64
        prevs = prev_hashes(history, fake)
        out = inject_hashes(script, fake, 'B' * 64, 'C' * 64, prevs)
        assert fake in out and prevs[0]['plugin'] in out
        print(f'--check 通过: 哈希注入逻辑 OK，prev 链 {[v["version"] for v in prevs]}，'
              f'spec 统计 {spec_stats()}，最近日志 {len(recent_changelog(3))} 字符')
        return 0
    if not args:
        print(__doc__)
        return 2
    version = args[0]
    if not re.fullmatch(r'v\d+\.\d+', version):
        raise SystemExit(f'版本号格式应为 vX.Y，收到 {version}')
    zip_path = os.path.join(FILES, f'SoloStone-0.7.0-zh-CN-{version}.zip')
    src_zip = os.path.join(FILES, f'SoloStone-0.7.0-zh-CN-{version}-source.zip')
    if (os.path.exists(zip_path) or os.path.exists(src_zip)) and not force:
        raise SystemExit(f'{version} 的包已存在，拒绝覆盖（确认要重打加 --force）')

    box_dir = os.path.join(HIDDEN, '盒子适配')
    if not os.path.isdir(box_dir) or not os.listdir(box_dir):
        raise SystemExit(f'盒子适配目录缺失或为空: {box_dir}')

    if os.path.isdir(STAGE):
        shutil.rmtree(STAGE)
    os.makedirs(STAGE)
    os.makedirs(FILES, exist_ok=True)
    for name in ['SoloStone.Plugin.dll', 'SabberStoneCore.dll']:
        shutil.copy2(f'/tmp/official/out/{name}', os.path.join(STAGE, name))
    shutil.copy2('/tmp/launcher/SoloStone-zh.exe', os.path.join(STAGE, 'SoloStone.exe'))
    shutil.copy2(os.path.join(HIDDEN, 'sync_hash_070.ps1'), os.path.join(STAGE, 'sync_hash.ps1'))
    shutil.copytree(box_dir, os.path.join(STAGE, '炉石传说盒子适配'))
    shutil.copy2(os.path.join(HIDDEN, 'CHANGELOG.md'), os.path.join(STAGE, 'CHANGELOG.md'))

    plugin_hash = sha256(os.path.join(STAGE, 'SoloStone.Plugin.dll'))
    core_hash = sha256(os.path.join(STAGE, 'SabberStoneCore.dll'))
    launcher_hash = sha256(os.path.join(STAGE, 'SoloStone.exe'))
    prevs = prev_hashes(history, plugin_hash)

    script = open(os.path.join(HIDDEN, 'install_zh_070.ps1'), encoding='utf-8-sig').read()
    script = inject_hashes(script, plugin_hash, core_hash, launcher_hash, prevs)
    with open(os.path.join(STAGE, 'install_zh.ps1'), 'w', encoding='utf-8-sig', newline='\r\n') as f:
        f.write(script.replace('\r\n', '\n'))

    with open(os.path.join(STAGE, '一键汉化.bat'), 'wb') as f:
        f.write(BAT.replace('\n', '\r\n').encode('gbk'))
    with open(os.path.join(STAGE, 'README.md'), 'w', encoding='utf-8', newline='\n') as f:
        f.write(make_readme(version, plugin_hash, core_hash, launcher_hash))

    # SHA256SUMS 覆盖包内全部文件（除自身），路径用 / 分隔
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

    with zipfile.ZipFile(src_zip, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        z.write('/tmp/official/patch_spec_070.json', 'zh_CN_translation/patch_spec_070.json')
        z.write('/tmp/launcher/launcher_zh.json', 'zh_CN_translation/launcher_zh.json')
        z.write('/tmp/patchtool-src/Program.cs', 'zh_CN_translation/patch_tool/Program.cs')
        z.write(os.path.join(HIDDEN, 'install_zh_070.ps1'), 'zh_CN_translation/install_zh.ps1')
        z.write(os.path.join(HIDDEN, 'sync_hash_070.ps1'), 'zh_CN_translation/sync_hash.ps1')
        for root, dirs, files in os.walk('/tmp/official/data_070'):
            for fn in files:
                full = os.path.join(root, fn)
                z.write(full, 'zh_CN_translation/data_070/' + os.path.relpath(full, '/tmp/official/data_070'))
        for fn in ['align070.py', 'make_facts_zh.py', 'merge_data070.py',
                   'package070.py', 'setup-toolchain.sh', 'build070.sh']:
            z.write(os.path.join(HIDDEN, fn), 'tools070/' + fn)
        for fn in sorted(os.listdir(os.path.join(HIDDEN, 'stubs'))):
            z.write(os.path.join(HIDDEN, 'stubs', fn), 'tools070/stubs/' + fn)
        z.write(HISTORY_PATH, 'tools070/hash_history.json')
        z.write(os.path.join(HIDDEN, 'CHANGELOG.md'), 'CHANGELOG.md')
        vlog = os.path.join(HIDDEN, f'verify-{version}.log')
        if os.path.exists(vlog):
            z.write(vlog, f'verify-{version}.log')
        z.writestr('README-0.7.0.md', make_rebuild_readme(version))
    print('source zip', src_zip, os.path.getsize(src_zip), sha256(src_zip))

    # 打包成功后滚动记录本版哈希
    history['versions'] = [v for v in history['versions'] if v['version'] != version]
    history['versions'].append({'version': version, 'plugin': plugin_hash,
                                 'core': core_hash, 'launcher': launcher_hash})
    with open(HISTORY_PATH, 'w', encoding='utf-8') as f:
        json.dump(history, f, ensure_ascii=False, indent=2)
        f.write('\n')
    print(f'hash_history.json 已记录 {version}')
    return 0

if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
