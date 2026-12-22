#!/usr/bin/env python3
# 迁移工具（0.8.0->0.8.1 一次性）：路径为构建机本地路径，重跑前按注释改 W/ZH_OLD/OUT。
"""0.8.1 数据合并：官方 0.8.1 资源为基底，叠加 v3.0.4 data_080 中文文本字段。"""
import json, os, shutil, collections
W=os.path.expanduser('~/workspace/goals/solostone/hidden_files/work081')
ZH_OLD=os.path.expanduser('~/workspace/goals/solostone/files/repo-v3.1/zh_CN_translation/data_080')
OUT=os.path.expanduser('~/workspace/goals/solostone/files/repo-v3.1/zh_CN_translation/data_081')
stats=collections.Counter()
def load(p):
    with open(p,encoding='utf-8-sig') as f: return json.load(f)
def save(o,p):
    os.makedirs(os.path.dirname(p),exist_ok=True)
    with open(p,'w',encoding='utf-8') as f: json.dump(o,f,ensure_ascii=False,indent=1)

# catalog: Description by Id (52 新皮肤 verify 转正，中文名已在旧表)
cat=load(f'{W}/res081/SoloStone.Shop.catalog-v1.json')
zh_desc={p['Id']:p['Description'] for p in load(f'{ZH_OLD}/shop/catalog-v1.json')['Products']}
for p in cat['Products']:
    assert p['Id'] in zh_desc, p['Id']
    p['Description']=zh_desc[p['Id']]; stats['catalog']+=1
save(cat,f'{OUT}/shop/catalog-v1.json')

# recipes: 资源未变，仍走官方基底+中文覆盖
rec=load(f'{W}/res081/SoloStone.Shop.recipes-v1.json')
zh_rec={r['id']:r for r in load(f'{ZH_OLD}/shop/recipes-v1.json')['recipes']}
for r in rec['recipes']:
    z=zh_rec[r['id']]
    r['name'],r['archetype'],r['preview']=z['name'],z['archetype'],z['preview']
    r['guide']['strategy']=z['guide']['strategy']; r['guide']['mulligan']=z['guide']['mulligan']
    stats['recipes']+=1
save(rec,f'{OUT}/shop/recipes-v1.json')

# npc decks / classic / wild: name by id
for name,res in [('decks-v1','SoloStone.Npc.decks-v1.json'),
                 ('classic-decks-v1','SoloStone.Npc.classic-decks-v1.json'),
                 ('wild-decks-v1','SoloStone.Npc.wild-decks-v1.json')]:
    off=load(f'{W}/res081/{res}')
    zh_names={d['id']:d.get('name') for d in load(f'{ZH_OLD}/npc/{name}.json')['decks']}
    for d in off['decks']:
        if d['id'] in zh_names and zh_names[d['id']]:
            d['name']=zh_names[d['id']]; stats[name]+=1
    save(off,f'{OUT}/npc/{name}.json')

# notables: BattleTag 保留，官方未变则沿用旧中文文件结构校验 id 集
off=load(f'{W}/res081/SoloStone.Npc.notables-v1.json')
old=load(f'{ZH_OLD}/npc/notables-v1.json')
assert json.dumps(off,sort_keys=True)==json.dumps(load(f'{W}/res080/SoloStone.Npc.notables-v1.json'),sort_keys=True)
shutil.copy(f'{ZH_OLD}/npc/notables-v1.json',f'{OUT}/npc/notables-v1.json'); stats['notables_copy']+=1

# personalities
per=load(f'{W}/res081/SoloStone.Npc.personalities-v1.json')
old_per={a['id']:a for a in load(f'{ZH_OLD}/npc/personalities-v1.json')['archetypes']}
for a in per['archetypes']:
    a['label']=old_per[a['id']]['label']; a['blurb']=old_per[a['id']]['blurb']; stats['personalities']+=1
save(per,f'{OUT}/npc/personalities-v1.json')

# runs: name/chapters/chooser/seats 中文覆盖，保留 0.8.1 新增 bossCardBack 等字段
for res,rel in [('SoloStone.Runs.dalaran-heist-v1.json','runs/dalaran-heist-v1.json'),
                ('SoloStone.Runs.tombs-of-terror-v1.json','runs/tombs-of-terror-v1.json'),
                ('SoloStone.Runs.loe-revival-v1.json','runs/loe-revival-v1.json'),
                ('SoloStone.Coop.nefarian-rises-v1.json','runs/nefarian-rises-v1.json')]:
    d=load(f'{W}/res081/{res}'); z=load(f'{ZH_OLD}/{rel}')
    d['name']=z['name']
    if 'chapters' in d and 'chapters' in z:
        assert len(d['chapters'])==len(z['chapters'])
        for c,zc in zip(d['chapters'],z['chapters']): c['name']=zc['name']
    for k in ['chooserTitle','chooserDescription','completeBanner']:
        if k in z.get('client',{}): d['client'][k]=z['client'][k]
    if 'seats' in d and 'seats' in z:
        for s,zs in zip(d['seats'],z['seats']):
            if 'name' in zs: s['name']=zs['name']
    save(d,f'{OUT}/{rel}'); stats['runs']+=1

# tombs loot buckets + boss decks: 官方未变，沿用旧中文（校验与 0.8.0 官方一致）
for res,rel in [('SoloStone.Tombs.loot-bundles.json','runs/tombs-loot-bundles.json'),
                ('SoloStone.Tombs.boss-decks.json','runs/tombs-boss-decks.json')]:
    assert open(f'{W}/res081/{res}','rb').read()==open(f'{W}/res080/{res}','rb').read(), res
    os.makedirs(os.path.dirname(f'{OUT}/{rel}'),exist_ok=True)
    shutil.copy(f'{ZH_OLD}/{rel}',f'{OUT}/{rel}'); stats['tombs_copy']+=1

# facts: 官方 0.8.1 Core 基底（49 卡 tags/text 更新）+ 中文卡名 by id
facts=load(f'{W}/rescore081/SabberStoneCore.Resources.Facts.violet-hold-2026-09.json')
old_facts=load(f'{ZH_OLD}/facts/facts_zh.json')
zhid={c['id']:c['name'] for c in old_facts['cards']}
zhid.update({c['id']:c['name'] for c in old_facts['overlay']['cards']})
def has_cjk(s): return any('\u4e00'<=ch<='\u9fff' for ch in s)
for label,cards in [('main',facts['cards']),('overlay',facts['overlay']['cards'])]:
    for c in cards:
        if c['id'] in zhid and has_cjk(zhid[c['id']]):
            c['name']=zhid[c['id']]; stats[label+'_zh']+=1
        else:
            stats[label+'_en_kept']+=1; print('facts en kept',label,c['id'],c['name'])
os.makedirs(f'{OUT}/facts',exist_ok=True)
with open(f'{OUT}/facts/facts_zh.json','w',encoding='utf-8') as f:
    json.dump(facts,f,ensure_ascii=False,separators=(',',':'))

shutil.copy(f'{ZH_OLD}/capital_zh.json',f'{OUT}/capital_zh.json')
shutil.copy(f'{ZH_OLD}/zh_ret_map.json',f'{OUT}/zh_ret_map.json')
print(stats)
