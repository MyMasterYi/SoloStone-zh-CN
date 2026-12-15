#!/usr/bin/env python3
"""把 0.6 汉化 patch_spec 按「方法签名 + 原文」迁移到 0.7 dump。
输入: /tmp/official/plugin-0.6.0.json, plugin-0.7.0.json
      /tmp/SoloStone-zh-CN-latest/zh_CN_translation/patch_spec.json
输出: /tmp/official/patch_spec_070.json, /tmp/official/align_report.json
"""
import json, collections, re

def load(p):
    with open(p, encoding='utf-8-sig') as f:
        return json.load(f)

d06 = load('/tmp/official/plugin-0.6.0.json')
d07 = load('/tmp/official/plugin-0.7.0.json')
spec = load('/tmp/SoloStone-zh-CN-latest/zh_CN_translation/patch_spec.json')

m06 = d06['methods']
m07 = d07['methods']

# 0.6 译文记忆: (method_full, original_en) -> zh ; 同一方法内同原文多处译文应一致
mem = {}
conflicts = []
for mi_s, reps in spec['methodReplacements'].items():
    mi = int(mi_s)
    method = m06[mi]
    for pos_s, zh in reps.items():
        pos = int(pos_s)
        en = method['strs'][pos]
        key = (method['full'], en)
        if key in mem and mem[key] != zh:
            conflicts.append((method['full'], en, mem[key], zh))
        mem[key] = zh

# 全局替换在 0.6 的命中位置（方法级优先，其余位置命中）
global_map = spec['globalReplacements']
method_replaced_pos = {(int(mi), int(p)) for mi, reps in spec['methodReplacements'].items() for p in reps}
global_hits_06 = collections.Counter()
for mi, method in enumerate(m06):
    for pos, s in enumerate(method['strs']):
        if (mi, pos) not in method_replaced_pos and s in global_map:
            global_hits_06[s] += 1

# 0.7 方法索引: full -> [indices]（重载签名不同，full 应唯一）
by_full = collections.defaultdict(list)
for i, m in enumerate(m07):
    by_full[m['full']].append(i)
dup_full = {k: v for k, v in by_full.items() if len(v) > 1}

# 模糊方法匹配: lambda 编号变化 / 签名变化时按规范化签名或 类型+方法名 找
def norm(full):
    s = re.sub(r'b__\d+_\d+', 'b__N', full)
    s = re.sub(r'DisplayClass\d+_\d+', 'DisplayClassN', s)
    return s

def tm(full):
    m = re.match(r'.*?\s(.+?)::([^(]+)\(', full)
    return (m.group(1), m.group(2)) if m else (full, '')

by_norm = collections.defaultdict(list)
by_tm = collections.defaultdict(list)
for i, m in enumerate(m07):
    by_norm[norm(m['full'])].append(i)
    by_tm[tm(m['full'])].append(i)

ui_en = load('/tmp/official/res-0.7.0/SoloStone.Ui.enUS.json')
ui_vals = list(ui_en.values())
ui_val_set = set(ui_vals)

# 迁移
new_reps = {}          # mi07 -> {pos: zh}
stats = collections.Counter()
lost = []              # 0.6 有译文但 0.7 方法/原文找不到
for (full, en), zh in mem.items():
    idxs = by_full.get(full) or by_norm.get(norm(full)) or by_tm.get(tm(full)) or []
    placed = 0
    for i in idxs:
        for pos, s in enumerate(m07[i]['strs']):
            if s == en:
                new_reps.setdefault(i, {})[pos] = zh
                placed += 1
    if placed:
        stats['migrated_entries'] += 1
        stats['migrated_places'] += placed
    elif en in ui_val_set or any(en in v for v in ui_vals):
        stats['covered_by_upstream_ui'] += 1
        lost.append({'full': full, 'en': en, 'zh': zh, 'why': 'covered by upstream ui-strings'})
    else:
        stats['string_changed_or_gone'] += 1
        lost.append({'full': full, 'en': en, 'zh': zh, 'why': 'string changed/removed'})

# 全局替换在 0.7 的命中（排除已被方法级覆盖的位置）
global_hits_07 = collections.Counter()
global_new_methods = []
fulls_06 = {m['full'] for m in m06}
for i, m in enumerate(m07):
    for pos, s in enumerate(m['strs']):
        if s in global_map and pos not in new_reps.get(i, {}):
            global_hits_07[s] += 1
            if m['full'] not in fulls_06:
                global_new_methods.append({'full': m['full'], 'en': s, 'zh': global_map[s]})

out_spec = {
    'note': '0.7.0 迁移版: methodReplacements 键为 plugin-0.7.0 dump 的 methods 下标; '
            '由 align070.py 按方法签名+原文从 0.6 v1.1 spec 迁移生成',
    'methodReplacements': {str(i): {str(p): zh for p, zh in sorted(reps.items())}
                           for i, reps in sorted(new_reps.items())},
    'globalReplacements': global_map,
}
with open('/tmp/official/patch_spec_070.json', 'w', encoding='utf-8') as f:
    json.dump(out_spec, f, ensure_ascii=False, indent=1)

report = {
    'stats': dict(stats),
    'conflicts': conflicts,
    'dup_full_07': dup_full,
    'lost': lost,
    'global_hits_06': dict(global_hits_06),
    'global_hits_07': dict(global_hits_07),
    'global_unused_07': [k for k in global_map if k not in global_hits_07],
    'global_in_new_methods': global_new_methods,
    'new_methods_count': len(new_reps),
    'new_places': sum(len(v) for v in new_reps.values()),
}
with open('/tmp/official/align_report.json', 'w', encoding='utf-8') as f:
    json.dump(report, f, ensure_ascii=False, indent=1)

print('stats', dict(stats))
print('conflicts', len(conflicts), 'dup_full', len(dup_full))
print('migrated spec: methods', len(new_reps), 'places', report['new_places'])
print('global hits 06', sum(global_hits_06.values()), '07', sum(global_hits_07.values()),
      'unused07', len(report['global_unused_07']), 'in new methods', len(global_new_methods))
print('lost', len(lost))
for x in lost[:15]:
    print(' LOST', x['why'], x['full'][:70], '|', x['en'][:60], '->', x['zh'][:30])
