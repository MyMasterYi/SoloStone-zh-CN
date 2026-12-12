# -*- coding: utf-8 -*-
"""把当前成品保存为一个可还原的版本快照。

用法：
    python tools/snapshot.py <版本说明> [--label v1]

正式发布时归档一次（不再做 -pre/-rcN 中间态）。
快照内容：两个 DLL + patch_spec.json + data_060 文本数据 + 构建脚本 + 工具源码
          + 发布包 zip（若 发布包/ 下有 zip，自动一并归档）。
不快照 work/（中间产物，体积大且可由脚本重建）与截图（放 版本归档/截图/ 下）。
"""
import argparse
import datetime
import hashlib
import json
import os
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE)
REPO = os.path.dirname(BASE)
ARCHIVE = os.path.join(REPO, "版本归档")


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest().upper()


def next_label():
    if not os.path.isdir(ARCHIVE):
        return "v01"
    nums = []
    for name in os.listdir(ARCHIVE):
        if name.startswith("v") and os.path.isdir(os.path.join(ARCHIVE, name)):
            try:
                nums.append(int(name[1:3]))
            except ValueError:
                pass
    return "v%02d" % (max(nums) + 1 if nums else 1)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("desc", help="本版说明（例如：首发基线 / 补译某类文本）")
    ap.add_argument("--label", help="版本代号，默认自动递增 vNN")
    ap.add_argument("--source", default=os.path.join(REPO, "0.6 汉化版"),
                    help="DLL 来源目录，默认 ../0.6 汉化版")
    args = ap.parse_args()

    label = args.label or next_label()
    stamp = datetime.datetime.now().strftime("%Y%m%d-%H%M")
    name = "%s_%s_%s" % (label, stamp, args.desc.replace(" ", "_").replace("/", "_"))
    dst = os.path.join(ARCHIVE, name)
    if os.path.exists(dst):
        raise SystemExit("目标已存在: " + dst)
    os.makedirs(dst)

    files = []
    for rel in ("SoloStone.Plugin.dll", "SabberStoneCore.dll"):
        src = os.path.join(args.source, rel)
        if not os.path.isfile(src):
            src = os.path.join(REPO, rel)
        shutil.copy2(src, os.path.join(dst, rel))
        files.append(rel)

    for rel in ("patch_spec.json", "rebuild.py", "zh_060.py", "zh_ui_round2.py",
                "zh_ui_round3.py", "zh_ui_round4.py", "zh_ui_round5.py",
                "en2zh_names.json", "ui_mapping_060.json",
                "patch_tool/Program.cs", "patch_tool/patch_tool.csproj"):
        src = os.path.join(BASE, rel)
        if os.path.isfile(src):
            out = os.path.join(dst, rel)
            os.makedirs(os.path.dirname(out), exist_ok=True)
            shutil.copy2(src, out)
            files.append(rel)

    for root, dirs, names in os.walk(os.path.join(BASE, "data_060")):
        for n in names:
            if not n.endswith(".json"):
                continue
            src = os.path.join(root, n)
            rel = os.path.relpath(src, BASE)
            out = os.path.join(dst, rel)
            os.makedirs(os.path.dirname(out), exist_ok=True)
            shutil.copy2(src, out)
            files.append(rel)
    for src_rel in ("tools/snapshot.py", "tools/apply_ui_round2.py", "tools/apply_ui_round3.py",
                    "tools/apply_ui_round4.py", "tools/apply_ui_round5.py", "tools/fix_terms.py",
                    "tools/gen_facts_zh.py", "tools/translate_previews.py", "tools/translate_guides.py"):
        src = os.path.join(BASE, src_rel)
        if os.path.isfile(src):
            out = os.path.join(dst, src_rel)
            os.makedirs(os.path.dirname(out), exist_ok=True)
            shutil.copy2(src, out)
            files.append(src_rel)

    # 发布包 zip 一并归档（正式版必备，便于以后整包回滚/重传）
    release_dir = os.path.join(REPO, "发布包")
    if os.path.isdir(release_dir):
        for n in sorted(os.listdir(release_dir)):
            if n.lower().endswith(".zip"):
                shutil.copy2(os.path.join(release_dir, n), os.path.join(dst, n))
                files.append(n)

    manifest = {
        "label": label,
        "created": datetime.datetime.now().isoformat(timespec="seconds"),
        "description": args.desc,
        "files": {rel: sha256(os.path.join(dst, rel)) for rel in files},
    }
    with open(os.path.join(dst, "manifest.json"), "w", encoding="utf-8") as f:
        json.dump(manifest, f, ensure_ascii=False, indent=2)
    print("已归档:", dst)
    for rel in ("SoloStone.Plugin.dll", "SabberStoneCore.dll"):
        if rel in manifest["files"]:
            print("  %-26s %s" % (rel, manifest["files"][rel]))


if __name__ == "__main__":
    main()