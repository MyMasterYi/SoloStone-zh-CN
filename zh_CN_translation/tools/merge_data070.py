#!/usr/bin/env python3
"""合并 0.7 中文数据资源到 /tmp/official/data_070/。
存量条目复用 data_060 中文，新增条目用 trans-*.json 翻译。"""
import json, os, shutil, collections

def load(p):
    with open(p, encoding='utf-8-sig') as f:
        return json.load(f)

def save(obj, p):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, 'w', encoding='utf-8') as f:
        json.dump(obj, f, ensure_ascii=False, indent=1)

SRC = '/tmp/SoloStone-zh-CN-latest/zh_CN_translation/data_060'
OUT = '/tmp/official/data_070'
stats = collections.Counter()

# catalog: 0.7 结构 + 中文描述
cat = load('/tmp/official/res-0.7.0/SoloStone.Shop.catalog-v1.json')
zh_desc = {p['Id']: p['Description'] for p in load(f'{SRC}/shop/catalog-v1.json')['Products']}
new_desc = load('/tmp/official/trans-catalog.json')['catalog']
for p in cat['Products']:
    if p['Id'] in zh_desc:
        p['Description'] = zh_desc[p['Id']]; stats['catalog_reuse'] += 1
    elif p['Id'] in new_desc:
        p['Description'] = new_desc[p['Id']]; stats['catalog_new'] += 1
    else:
        stats['catalog_missing'] += 1; print('catalog missing', p['Id'])
save(cat, f'{OUT}/shop/catalog-v1.json')

# recipes: 0.7 结构 + 中文 name/archetype/preview/guide
rec = load('/tmp/official/res-0.7.0/SoloStone.Shop.recipes-v1.json')
zh_rec = {r['id']: r for r in load(f'{SRC}/shop/recipes-v1.json')['recipes']}
new_rec = load('/tmp/official/trans-recipes.json')
for r in rec['recipes']:
    if r['id'] in zh_rec:
        z = zh_rec[r['id']]
        r['name'], r['archetype'], r['preview'] = z['name'], z['archetype'], z['preview']
        r['guide']['strategy'] = z['guide']['strategy']
        r['guide']['mulligan'] = z['guide']['mulligan']
        stats['recipes_reuse'] += 1
    elif r['id'] in new_rec:
        z = new_rec[r['id']]
        r['name'], r['archetype'], r['preview'] = z['name'], z['archetype'], z['preview']
        r['guide']['strategy'] = z['strategy']
        r['guide']['mulligan'] = z['mulligan']
        stats['recipes_new'] += 1
    else:
        stats['recipes_missing'] += 1; print('recipe missing', r['id'])
save(rec, f'{OUT}/shop/recipes-v1.json')

# 未变化的 NPC 数据直接复用中文版
for rel in ['npc/decks-v1.json', 'npc/classic-decks-v1.json',
            'npc/notables-v1.json', 'npc/personalities-v1.json',
            'capital_zh.json']:
    os.makedirs(os.path.dirname(f'{OUT}/{rel}'), exist_ok=True)
    shutil.copy(f'{SRC}/{rel}', f'{OUT}/{rel}')
    stats['copied'] += 1

# 狂野 NPC 卡组名
wild = load('/tmp/official/res-0.7.0/SoloStone.Npc.wild-decks-v1.json')
wild_names = load('/tmp/official/trans-catalog.json')['wildDecks']
for d in wild['decks']:
    if d['id'] in wild_names:
        d['name'] = wild_names[d['id']]; stats['wild_decks'] += 1
    else:
        stats['wild_missing'] += 1; print('wild missing', d['id'])
save(wild, f'{OUT}/npc/wild-decks-v1.json')

# zh_ret_map: 加狂野段位（须排在 Legend 之前，Replace 是顺序执行的）
ret = load(f'{SRC}/zh_ret_map.json')
for t in ret['targets']:
    if t['type'] == 'LocalLadderMilestones' and t['method'] == 'DisplayName':
        t['pairs'] = [['Wild Legend', '狂野传说'], ['Wild ', '狂野']] + t['pairs']
save(ret, f'{OUT}/zh_ret_map.json')

print(stats)
