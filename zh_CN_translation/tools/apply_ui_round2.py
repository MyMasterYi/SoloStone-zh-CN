# -*- coding: utf-8 -*-
"""把 zh_ui_round2.py 的精确译文合并进 patch_spec.json。

用法：
    python tools/apply_ui_round2.py --dump <en060.json> [--spec patch_spec.json] [--dry-run]

en060.json 由 patch_tool 的 dump 命令从官方 0.6.0 DLL 导出：
    dotnet patch_tool.dll dump <官方.dll> en060.json <资源导出目录>

定位方式：类型名 + 方法名 + ldstr 下标 + 原文校验；原文不符则报错跳过，绝不盲改。
"""
import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)

from zh_ui_round2 import ROUND2, STARTER_DECKS, CLASSIC_STARTER  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dump", required=True, help="官方 0.6.0 DLL 的 dump JSON")
    ap.add_argument("--spec", default=os.path.join(ROOT, "patch_spec.json"))
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    dump = json.load(open(args.dump, encoding="utf-8"))
    spec = json.load(open(args.spec, encoding="utf-8"))
    methods = dump["methods"]

    index = {}
    for i, m in enumerate(methods):
        index.setdefault((m["type"], m["name"]), []).append(i)

    spec_methods = spec["methodReplacements"]
    added = 0
    problems = []

    def put(mi, si, en, zh, label):
        nonlocal added
        key = str(mi)
        bucket = spec_methods.setdefault(key, {})
        skey = str(si)
        if skey in bucket:
            if bucket[skey] != zh:
                problems.append("冲突 %s: 已有 %r，新译 %r" % (label, bucket[skey], zh))
            return
        bucket[skey] = zh
        added += 1

    for typ, name, si, en, zh in ROUND2:
        hits = index.get((typ, name), [])
        matched = [mi for mi in hits if si < len(methods[mi]["strs"]) and methods[mi]["strs"][si] == en]
        if not matched:
            actual = [methods[mi]["strs"][si] if si < len(methods[mi]["strs"]) else None for mi in hits]
            problems.append("未匹配 %s.%s[%d] 期望 %r，实际 %r" % (typ, name, si, en, actual))
            continue
        for mi in matched:
            put(mi, si, en, zh, "%s.%s[%d]" % (typ, name, si))

    for typ, name, mapping in (("LocalDecks", ".cctor", STARTER_DECKS),
                               ("LocalDecks/<>c", "<.cctor>b__0_35", CLASSIC_STARTER)):
        if (typ, name) not in index:
            problems.append("未找到方法 %s.%s" % (typ, name))
            continue
        for mi in index.get((typ, name), []):
            for si, en in enumerate(methods[mi]["strs"]):
                if en in mapping:
                    put(mi, si, en, mapping[en], "%s.%s[%d]" % (typ, name, si))

    print("新增替换 %d 条，方法数 %d" % (added, len(spec_methods)))
    if problems:
        print("问题 %d 条:" % len(problems))
        for p in problems:
            print("  -", p)

    if not args.dry_run:
        json.dump(spec, open(args.spec, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print("已写入", args.spec)
    else:
        print("(dry-run，未写入)")


if __name__ == "__main__":
    main()
