#!/usr/bin/env python3
"""从官方 0.7 SabberStoneCore facts 生成中文卡名库。
复用 0.6 facts_zh 的中文名（按 id，含人工修正），新卡用 en2zh_names 官方译名。
只改 name 字段。"""
import json, collections, os

def load(p):
    with open(p, encoding='utf-8-sig') as f:
        return json.load(f)

facts = load('/tmp/official/res-core-0.7.0/SabberStoneCore.Resources.Facts.violet-hold-2026-09.json')
zh06 = load('/tmp/SoloStone-zh-CN-latest/zh_CN_translation/data_060/facts/facts_zh.json')
en2zh = load('/tmp/SoloStone-zh-CN-latest/zh_CN_translation/en2zh_names.json')

zh_by_id = {}
for c in zh06['cards']:
    zh_by_id[c['id']] = c['name']
for c in zh06['overlay']['cards']:
    zh_by_id.setdefault(c['id'], c['name'])

def has_cjk(s):
    return any('\u4e00' <= ch <= '\u9fff' for ch in s)

stats = collections.Counter()
unmatched = []

def convert(cards, label):
    for c in cards:
        en = c['name']
        if c['id'] in zh_by_id and has_cjk(zh_by_id[c['id']]):
            c['name'] = zh_by_id[c['id']]
            stats[label + '_reuse'] += 1
        elif en in en2zh:
            c['name'] = en2zh[en]
            stats[label + '_en2zh'] += 1
        elif en.strip() in en2zh:
            c['name'] = en2zh[en.strip()]
            stats[label + '_en2zh_strip'] += 1
        else:
            stats[label + '_unmatched'] += 1
            unmatched.append((label, c['id'], en))

convert(facts['cards'], 'main')
convert(facts['overlay']['cards'], 'overlay')
print(stats)
print('unmatched', unmatched)

os.makedirs('/tmp/official/data_070/facts', exist_ok=True)
with open('/tmp/official/data_070/facts/facts_zh.json', 'w', encoding='utf-8') as f:
    json.dump(facts, f, ensure_ascii=False, separators=(',', ':'))
print('size', os.path.getsize('/tmp/official/data_070/facts/facts_zh.json'))
