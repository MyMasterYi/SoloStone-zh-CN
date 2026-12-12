# -*- coding: utf-8 -*-
"""生成程序集补丁规格：方法级精确替换 + 新增 UI 文本全局替换。

若直接按字符串值全局替换 0.6 程序集，
会把 'Career' / 'Collection' / 'Diamond' 这类同时用于成就判定逻辑的常量也改掉。
因此这里按方法与下标精确定位，只记录需要汉化的位置。
"""
import json, os, re, sys
from difflib import SequenceMatcher
from collections import defaultdict

# 工作目录：放 dump 产物 zh050.json / en060.json 及 patch_spec.json；默认本目录，可用环境变量覆盖
BASE = os.environ.get('SOLOSTONE_WORK', os.path.dirname(os.path.abspath(__file__)))
# zh_060.py 位于上一级 zh_CN_translation/
ZH_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE)
sys.path.insert(0, ZH_DIR)
ZH = json.load(open(os.path.join(BASE, 'zh050.json'), encoding='utf-8'))
EN = json.load(open(os.path.join(BASE, 'en060.json'), encoding='utf-8'))
UI_ZH = __import__('zh_060').UI_ZH
HAN = re.compile(r'[\u4e00-\u9fff]')
def is_zh(s): return bool(HAN.search(s))
def key(m): return m['type'] + '::' + m['name']

# en060 methods 数组下标 -> 候选
en_by_key = defaultdict(list)
for ci, m in enumerate(EN['methods']):
    en_by_key[key(m)].append((ci, m))

by_method = defaultdict(dict)   # ci -> {pos: zh}
pairs = 0
for a in ZH['methods']:
    zs = a['strs']
    if not any(is_zh(s) for s in zs):
        continue
    cands = en_by_key.get(key(a))
    if not cands:
        continue
    best, best_score, best_sm = None, -1, None
    aset = set(s for s in zs if not is_zh(s))
    for ci, c in cands:
        sm = SequenceMatcher(None, zs, c['strs'], autojunk=False)
        common = sum(len(x) for x in aset.intersection(c['strs']))
        blocks = sum(b.size for b in sm.get_matching_blocks())
        score = common + blocks * 100
        if score > best_score:
            best, best_score, best_sm = (ci, c), score, sm
    if best is None:
        continue
    ci, c = best
    cs = c['strs']
    for tag, i1, i2, j1, j2 in best_sm.get_opcodes():
        if tag == 'equal':
            continue
        az, cz = zs[i1:i2], cs[j1:j2]
        if len(az) != len(cz):
            continue
        for off, (x, y) in enumerate(zip(az, cz)):
            if is_zh(x) and not is_zh(y) and y:
                by_method[ci][str(j1 + off)] = x
                pairs += 1

# 对齐漏掉的补漏（均为纯 UI 标签）
EXTRA = {'Help': '帮助', "Show Opponents' Pets": '显示对手的宠物', 'Not a Standard Deck': '不是标准卡组'}

# 危险误配：单独的英文句号
for ci, d in by_method.items():
    for pos in [p for p, v in d.items() if not re.search(r'[\w]', EN['methods'][ci]['strs'][int(p)]) and len(v) > 5]:
        del d[pos]

# 全局替换：0.6 新增 UI 文本 + 补漏（这些词在 0.6 中的用法已核对，均为显示文本）
global_map = {k: v for k, v in UI_ZH.items()}
global_map.update(EXTRA)
# 若某个新增词已被方法级精确替换覆盖，从全局表里移除以免重复/越界
covered_en = set()
for ci, d in by_method.items():
    for p in d:
        covered_en.add(EN['methods'][ci]['strs'][int(p)])
for k in list(global_map):
    if k in covered_en:
        del global_map[k]

spec = {
    'note': 'methodReplacements 的键是 en060 dump 中 methods 数组的下标，pos 是该方法内第 N 个 ldstr（从 0 计）',
    'methodReplacements': {str(k): v for k, v in sorted(by_method.items())},
    'globalReplacements': global_map,
}
out = os.path.join(BASE, 'patch_spec.json')
json.dump(spec, open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('方法级替换:', pairs, '处，覆盖', len(by_method), '个方法')
print('全局替换(新增 UI):', len(global_map), '条')
print('输出:', out)

# 检查：方法级替换里有多少涉及逻辑方法（提示用）
logic = [m for m in EN['methods'] if re.search(r'LocalProfile\.|ValidWitness|EligibleWin|LadderRules\.|PremiumName', m['type'] + '.' + m['name'])]
print('\n涉及逻辑方法的方法级替换（均为精确替换）:')
n = 0
for ci, d in by_method.items():
    m = EN['methods'][ci]
    if re.search(r'LocalProfile\.|ValidWitness|EligibleWin|LadderRules\.|PremiumName', m['type'] + '.' + m['name']):
        for p, zh in d.items():
            print('  ', m['type'].split('.')[-1] + '.' + m['name'], repr(m['strs'][int(p)][:40]), '=>', repr(zh[:30]))
            n += 1
print('  合计', n)
