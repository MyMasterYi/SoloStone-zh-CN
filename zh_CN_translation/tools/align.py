# -*- coding: utf-8 -*-
"""从官方 DLL 的 ldstr 序列中整理「英文原串 -> 中文译串」映射。"""
import json, re, os, sys
from difflib import SequenceMatcher
from collections import defaultdict

# 工作目录：放 dump 产物 zh050.json / en060.json 及中间文件；默认本目录，可用环境变量覆盖
BASE = os.environ.get('SOLOSTONE_WORK', os.path.dirname(os.path.abspath(__file__)))
ZH = json.load(open(os.path.join(BASE, 'zh050.json'), encoding='utf-8'))
EN = json.load(open(os.path.join(BASE, 'en060.json'), encoding='utf-8'))

HAN = re.compile(r'[\u4e00-\u9fff]')
def is_zh(s): return bool(HAN.search(s))

def key(m): return m['type'] + '::' + m['name']

# 0.6 按 key 索引
en_by_key = defaultdict(list)
for m in EN['methods']:
    en_by_key[key(m)].append(m)

mapping = {}          # en -> zh
conflicts = defaultdict(set)
pairs = 0
matched_methods = 0
zh_strs = set()
unmatched_zh = []

for a in ZH['methods']:
    zs = a['strs']
    zh_strs.update(s for s in zs if is_zh(s))
    cands = en_by_key.get(key(a))
    if not cands:
        unmatched_zh.extend([s for s in zs if is_zh(s)])
        continue
    # 选与汉化版共有英文串最多的方法
    best, best_score, best_sm = None, -1, None
    aset = set(s for s in zs if not is_zh(s))
    for c in cands:
        sm = SequenceMatcher(None, zs, c['strs'], autojunk=False)
        common = sum(len(x) for x in aset.intersection(c['strs']))
        blocks = sum(b.size for b in sm.get_matching_blocks())
        score = common + blocks * 100
        if score > best_score:
            best, best_score, best_sm = c, score, sm
    if best is None:
        unmatched_zh.extend([s for s in zs if is_zh(s)])
        continue
    matched_methods += 1
    cs = best['strs']
    for tag, i1, i2, j1, j2 in best_sm.get_opcodes():
        if tag == 'equal':
            continue
        az, cz = zs[i1:i2], cs[j1:j2]
        if len(az) == len(cz):
            for x, y in zip(az, cz):
                if is_zh(x) and not is_zh(y) and len(y.strip()) > 0:
                    pairs += 1
                    conflicts[y].add(x)
                    mapping.setdefault(y, x)
        elif len(az) == 1 and len(cz) == 1:
            x, y = az[0], cz[0]
            if is_zh(x) and not is_zh(y) and len(y.strip()) > 0:
                pairs += 1
                conflicts[y].add(x)
                mapping.setdefault(y, x)

# 冲突：同一英文串对应多个中文译文 -> 取出现频次最高/最长共识，其余丢弃
conflict_list = {k: sorted(v) for k, v in conflicts.items() if len(v) > 1}
for k, v in conflict_list.items():
    # 保留最长的（通常最完整），短的多半是误配
    mapping[k] = max(v, key=len)

# 不再用启发式过滤：映射本身来自逐条核对的真实字符串替换。
# 改用置信度标注：若英文原串在汉化 DLL 中已消失，说明它确实被翻译（高置信）；
# 若仍存在，可能是别处复用的同一常量，或序列对齐误配（低置信，人工复核）。
zh_all = set()
for m in ZH['methods']:
    zh_all.update(m['strs'])
en060_all = set()
for m in EN['methods']:
    en060_all.update(m['strs'])

clean, lowconf = {}, {}
for k, v in mapping.items():
    if not k or not v or k == v: continue
    if not is_zh(v): continue
    clean[k] = v
    if k in zh_all or k not in en060_all:
        lowconf[k] = v

out = os.path.join(BASE, 'ui_mapping.json')
json.dump(clean, open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1, sort_keys=True)
json.dump(lowconf, open(os.path.join(BASE, 'ui_mapping_lowconf.json'), 'w', encoding='utf-8'),
          ensure_ascii=False, indent=1, sort_keys=True)

print('已有中文 ldstr:', len(zh_strs), ' 去重后')
print('匹配到的方法数:', matched_methods, '/', len(ZH['methods']))
print('抽取配对次数:', pairs, ' 去重映射:', len(mapping), ' 清洗后:', len(clean))
print('冲突英文串:', len(conflict_list))
print('未匹配方法中的中文串:', len(set(unmatched_zh)))
print('输出:', out)
print('\n--- 映射样例 ---')
for k in list(clean)[:25]:
    print(repr(k[:70]), '=>', repr(clean[k][:70]))
