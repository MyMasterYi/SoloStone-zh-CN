# -*- coding: utf-8 -*-
"""把 zh_ui_round4.py 的补译合并进 patch_spec.json。

与 round3 的区别：只做精确条目（类型 + 方法 + 下标 + 原文校验），没有批量卡名。

用法：
    python tools/apply_ui_round4.py --dump work/en060.json [--spec ...] [--dry-run]
"""
import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)

from zh_ui_round4 import ROUND4  # noqa: E402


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

    for typ, name, si, en, zh in ROUND4:
        hits = index.get((typ, name), [])
        matched = [mi for mi in hits
                   if si < len(methods[mi]["strs"]) and methods[mi]["strs"][si] == en]
        if not matched:
            actual = [methods[mi]["strs"][si] if si < len(methods[mi]["strs"]) else None
                      for mi in hits]
            problems.append("未匹配 %s.%s[%d] 期望 %r，实际 %r" % (typ, name, si, en, actual))
            continue
        for mi in matched:
            bucket = spec_methods.setdefault(str(mi), {})
            skey = str(si)
            if skey in bucket:
                if bucket[skey] != zh:
                    problems.append("冲突 %s.%s[%d]: 已有 %r，新译 %r"
                                    % (typ, name, si, bucket[skey], zh))
                continue
            bucket[skey] = zh
            added += 1

    print("新增替换 %d 条，覆盖方法 %d 个" % (added, len(spec_methods)))
    if problems:
        print("问题 %d 条:" % len(problems))
        for p in problems:
            print("  -", p)

    if not args.dry_run:
        json.dump(spec, open(args.spec, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print("已写入", args.spec)
    else:
        print("(dry-run，未写入)")

    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
