# -*- coding: utf-8 -*-
"""从官方 SoloStone 0.6.0 重新生成中文版的两个程序集：

  SoloStone.Plugin.dll   界面文案（patch_spec.json 的方法级精确替换 + 数据资源）
  SabberStoneCore.dll    卡牌库（facts 里的卡名换中文）

用法：
    python rebuild.py --official <官方 Plugin.dll> [--official-core <官方 SabberStoneCore.dll>]
                      [--out <输出 Plugin.dll>] [--out-core <输出 SabberStoneCore.dll>] [--refs ...]

说明：
  patch_spec.json 的「方法下标」针对官方 0.6.0 程序集生成，必须用同一个官方 DLL；
  脚本校验 SHA-256，不匹配拒绝执行。官方原版可从游戏目录的 .bak 备份取得。
"""
import argparse
import hashlib
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)

# 官方 0.6.0 基线
OFFICIAL_SHA256 = "2225A89C45C5D7882CF078F8B2E392F191504B3DB879A33EC9B21A1BE6ED4F0F"
OFFICIAL_CORE_SHA256 = "ED669FC870C377BBFFE740F727C02F2B3A42D5C88F565269A21980893F00B63C"
# 本仓库产出的中文版（用于识别"误把成品当原版传入"的情况）
ZH_DLL_SHA256 = "0D0D19FCE1368B4CCD7C3291F9A5717A114E3285417B5B747837A745731D9B5C"
ZH_CORE_SHA256 = "5aaedc7dc48fbecfb77d5180ecc51c3017f910a84169a99e7fb6d158da065a53"

FACTS_RESOURCE = "SabberStoneCore.Resources.Facts.violet-hold-2026-09.json"


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest().upper()


def default_client():
    local = os.environ.get("LOCALAPPDATA", "")
    inst = os.path.join(local, "SoloStone", "install.json")
    if not os.path.isfile(inst):
        return None
    try:
        return json.load(open(inst, encoding="utf-8")).get("clientPath")
    except Exception:
        return None


def default_refs():
    root = default_client()
    if not root:
        return []
    return [os.path.join(root, "Hearthstone_Data", "Managed"),
            os.path.join(root, "BepInEx", "core")]


def run(cmd, cwd=None):
    print(">", " ".join(cmd), flush=True)
    return subprocess.check_call(cmd, cwd=cwd)


def require_official(path, expected, label):
    digest = sha256(path)
    print("%s: %s" % (label, path))
    print("SHA-256 :", digest)
    if digest == expected:
        return
    if digest in (ZH_DLL_SHA256.upper(), ZH_CORE_SHA256.upper()):
        sys.exit("这是已汉化的 %s，不是官方原版。请提供官方 0.6.0 的文件（可从 .bak 备份或安装包取得）。" % label)
    sys.exit("SHA-256 与官方 0.6.0 的 %s 不匹配，拒绝继续。" % label)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--official", help="官方原版 SoloStone.Plugin.dll")
    ap.add_argument("--official-core", help="官方原版 SabberStoneCore.dll")
    ap.add_argument("--out", default=os.path.join(REPO, "SoloStone.Plugin.dll"), help="输出 Plugin.dll")
    ap.add_argument("--out-core", default=os.path.join(REPO, "SabberStoneCore.dll"), help="输出 SabberStoneCore.dll")
    ap.add_argument("--skip-core", action="store_true", help="只重建插件，不动卡牌库")
    ap.add_argument("--refs", action="append", default=[], help="额外的程序集参考目录")
    args = ap.parse_args()

    root = default_client()
    if not args.official and root:
        args.official = os.path.join(root, "BepInEx", "plugins", "SoloStone.Plugin.dll")
    if not args.official_core and root:
        args.official_core = os.path.join(root, "BepInEx", "plugins", "SabberStoneCore.dll")
    if not args.official or not os.path.isfile(args.official):
        sys.exit("找不到官方 Plugin.dll，请用 --official 指定路径。")

    require_official(args.official, OFFICIAL_SHA256, "Plugin.dll")

    tool_dir = os.path.join(HERE, "patch_tool")
    tool_dll = os.path.join(tool_dir, "bin", "Debug", "net10.0", "patch_tool.dll")
    spec = os.path.join(HERE, "patch_spec.json")
    data = os.path.join(HERE, "data_060")
    refs = default_refs() + args.refs

    run(["dotnet", "build", "-v", "q", "--nologo"], cwd=tool_dir)
    run(["dotnet", tool_dll, "patch", args.official, args.out, spec, data] + refs)
    # DeckStatsText.ClassName 不能靠改字符串完成（默认分支是首字母大写拼接），单独重写方法体。
    # 它只用于显示；存档与统计键存的是枚举形态，另一处 LocalCoreProgression.ClassName 涉及 Enum.Parse，保持英文。
    # 注意：Cecil 不能就地写同一个文件，先写临时文件再替换。
    tmp = args.out + ".classzh.tmp"
    plugin_dir = os.path.dirname(os.path.abspath(args.official))
    run(["dotnet", tool_dll, "classzh", args.out, tmp] + refs + [plugin_dir])
    os.replace(tmp, args.out)
    # RecipeLibrary.Capital：把 recipes 里的 difficulty / style token 换成中文（商店卡组详情那行「环境，中等，控制」）。
    # 同样不能就地写，先写临时文件。
    cap_map = os.path.join(data, "capital_zh.json")
    if os.path.isfile(cap_map):
        tmp2 = args.out + ".zhcap.tmp"
        run(["dotnet", tool_dll, "zhcap", args.out, tmp2, cap_map] + refs + [plugin_dir])
        os.replace(tmp2, args.out)
    # zhret：在若干纯显示方法的返回值上插入字符串替换，处理运行时拼出来的职业名/段位名/奖励类型。
    # 不改 LocalCoreProgression.ClassName 本体（它是 Enum.Parse 的解析键），只改调用方返回值。
    ret_map = os.path.join(data, "zh_ret_map.json")
    if os.path.isfile(ret_map):
        tmp3 = args.out + ".zhret.tmp"
        run(["dotnet", tool_dll, "zhret", args.out, tmp3, ret_map] + refs + [plugin_dir])
        os.replace(tmp3, args.out)
    run(["dotnet", tool_dll, "verify", args.official, args.out, "--skip-il"])
    print("\n中文 Plugin.dll:", args.out)
    print("SHA-256 :", sha256(args.out))

    if not args.skip_core:
        if not args.official_core or not os.path.isfile(args.official_core):
            sys.exit("找不到官方 SabberStoneCore.dll，请用 --official-core 指定，或加 --skip-core。")
        require_official(args.official_core, OFFICIAL_CORE_SHA256, "SabberStoneCore.dll")
        facts = os.path.join(data, "facts", "facts_zh.json")
        if not os.path.isfile(facts):
            sys.exit("缺少中文卡牌库: " + facts)
        run(["dotnet", tool_dll, "res", args.official_core, args.out_core, FACTS_RESOURCE, facts] + refs)
        run(["dotnet", tool_dll, "verify", args.official_core, args.out_core])
        print("\n中文 SabberStoneCore.dll:", args.out_core)
        print("SHA-256 :", sha256(args.out_core))

    print("\n下一步：用 一键汉化.bat 部署到游戏目录（会自动备份并同步两个文件的哈希）。")


if __name__ == "__main__":
    main()
