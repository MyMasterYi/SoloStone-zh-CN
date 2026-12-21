#!/usr/bin/env python3
import json,os,shutil,collections
def load(p):
 with open(p,encoding='utf-8-sig') as f:return json.load(f)
def save(o,p):
 os.makedirs(os.path.dirname(p),exist_ok=True)
 with open(p,'w',encoding='utf-8') as f:json.dump(o,f,ensure_ascii=False,indent=1)
OLD='/home/hatch/workspace/goals/solostone/files/repo-v2.14/zh_CN_translation/data_070'
OUT='/tmp/s080/data_080'; stats=collections.Counter()
newzh=load('/tmp/s080/data_new_zh.json')
hs=load('/tmp/s080/hsjson_zh.json'); hs_by_id={c['id']:c['name'] for c in hs}
# catalog
cat=load('/tmp/s080/res/SoloStone.Shop.catalog-v1.json')
zh_desc={p['Id']:p['Description'] for p in load(f'{OLD}/shop/catalog-v1.json')['Products']}
for p in cat['Products']:
 if p['Id'] in zh_desc: p['Description']=zh_desc[p['Id']];stats['catalog_reuse']+=1
 elif p['Id'].startswith('heroskin-') and p['Id'][9:] in hs_by_id:
  p['Description']=hs_by_id[p['Id'][9:]];stats['catalog_skin_official']+=1
 elif p['Id'] in newzh['catalog']: p['Description']=newzh['catalog'][p['Id']];stats['catalog_new']+=1
 else: stats['catalog_missing']+=1;print('catalog missing',p['Id'],p['Description'])
save(cat,f'{OUT}/shop/catalog-v1.json')
# recipes
rec=load('/tmp/s080/res/SoloStone.Shop.recipes-v1.json')
zh_rec={r['id']:r for r in load(f'{OLD}/shop/recipes-v1.json')['recipes']}
for r in rec['recipes']:
 if r['id'] in zh_rec:
  z=zh_rec[r['id']];r['name'],r['archetype'],r['preview']=z['name'],z['archetype'],z['preview']
  r['guide']['strategy']=z['guide']['strategy'];r['guide']['mulligan']=z['guide']['mulligan'];stats['recipes_reuse']+=1
 elif r['id'] in newzh['recipes']:
  z=newzh['recipes'][r['id']];r['name'],r['archetype'],r['preview']=z['name'],z['archetype'],z['preview']
  r['guide']['strategy']=z['strategy'];r['guide']['mulligan']=z['mulligan'];stats['recipes_new']+=1
 else: stats['recipes_missing']+=1;print('recipe missing',r['id'])
save(rec,f'{OUT}/shop/recipes-v1.json')
# npc decks/classic/notables: official unchanged? use official 0.8 structure + old zh names by id where applicable
for name,res in [('decks-v1','SoloStone.Npc.decks-v1.json'),('classic-decks-v1','SoloStone.Npc.classic-decks-v1.json')]:
 off=load('/tmp/s080/res/'+res); old=load(f'{OLD}/npc/{name}.json')
 zh_names={d['id']:d.get('name') for d in old['decks']}
 for d in off['decks']:
  if d['id'] in zh_names and zh_names[d['id']]: d['name']=zh_names[d['id']];stats[name+'_name_reuse']+=1
 save(off,f'{OUT}/npc/{name}.json')
# notables: copy old zh if structure same ids, else official (names are BattleTags kept)
shutil.copy(f'{OLD}/npc/notables-v1.json',f'{OUT}/npc/notables-v1.json');stats['notables_copy']+=1
# personalities: official 0.8 + old zh label/blurb, new zh overrides
per=load('/tmp/s080/res/SoloStone.Npc.personalities-v1.json')
old_per={a['id']:a for a in load(f'{OLD}/npc/personalities-v1.json')['archetypes']}
for a in per['archetypes']:
 if a['id'] in newzh.get('personalities',{}):
  a['label']=newzh['personalities'][a['id']]['label'];a['blurb']=newzh['personalities'][a['id']]['blurb'];stats['pers_new']+=1
 elif a['id'] in old_per:
  a['label']=old_per[a['id']]['label'];a['blurb']=old_per[a['id']]['blurb'];stats['pers_reuse']+=1
save(per,f'{OUT}/npc/personalities-v1.json')
# wild decks
wild=load('/tmp/s080/res/SoloStone.Npc.wild-decks-v1.json')
zh_names={d['id']:d.get('name') for d in load(f'{OLD}/npc/wild-decks-v1.json')['decks']}
for d in wild['decks']:
 if d['id'] in zh_names: d['name']=zh_names[d['id']];stats['wild_reuse']+=1
 elif d['id'] in newzh['wildDecks']: d['name']=newzh['wildDecks'][d['id']];stats['wild_new']+=1
 else: stats['wild_missing']+=1;print('wild missing',d['id'])
save(wild,f'{OUT}/npc/wild-decks-v1.json')
# facts: official 0.8 core + zh names by id (old) / hsjson official (new)
facts=load('/tmp/s080/rescore/SabberStoneCore.Resources.Facts.violet-hold-2026-09.json')
old_facts=load(f'{OLD}/facts/facts_zh.json')
zhid={c['id']:c['name'] for c in old_facts['cards']};zhid.update({c['id']:c['name'] for c in old_facts['overlay']['cards']})
def has_cjk(s):return any('\u4e00'<=ch<='\u9fff' for ch in s)
for label,cards in [('main',facts['cards']),('overlay',facts['overlay']['cards'])]:
 for c in cards:
  if c['id'] in zhid and has_cjk(zhid[c['id']]):c['name']=zhid[c['id']];stats[label+'_reuse']+=1
  elif c['id'] in hs_by_id:c['name']=hs_by_id[c['id']];stats[label+'_official_new']+=1
  else:stats[label+'_unmatched']+=1;print('facts unmatched',label,c['id'],c['name'])
os.makedirs(f'{OUT}/facts',exist_ok=True)
with open(f'{OUT}/facts/facts_zh.json','w',encoding='utf-8') as f:json.dump(facts,f,ensure_ascii=False,separators=(',',':'))
# capital + zh_ret_map (update MonsterHunt state machine)
shutil.copy(f'{OLD}/capital_zh.json',f'{OUT}/capital_zh.json')
ret=load(f'{OLD}/zh_ret_map.json')
for t in ret['callTargets']:
 if t['type']=='MonsterHuntAchievements/<Feats>d__8':t['type']='MonsterHuntAchievements/<Feats>d__11';stats['zhcall_type_updated']+=1
save(ret,f'{OUT}/zh_ret_map.json')
# new adventure resources: translate name/chapters/chooser fields
runs={
 'SoloStone.Runs.dalaran-heist-v1.json':('runs/dalaran-heist-v1.json',{'name':'达拉然大劫案','chapters':['达拉然银行','紫罗兰监狱','达拉然街道','达拉然下水道','肯瑞托城塞']}),
 'SoloStone.Runs.tombs-of-terror-v1.json':('runs/tombs-of-terror-v1.json',{'name':'奥丹姆奇兵','chapters':['失落之城','灼热沙丘','守护者之墓','起源大厅','太阳圣殿']}),
 'SoloStone.Runs.loe-revival-v1.json':('runs/loe-revival-v1.json',{'name':'探险者协会：复活！','chooserTitle':'探险者协会：复活！','chooserDescription':'跟随伊莉斯穿越奥丹姆，重组探险者协会，击败黑暗法老特卡恩。','completeBanner':'奥丹姆得救了！'}),
 'SoloStone.Coop.nefarian-rises-v1.json':('runs/nefarian-rises-v1.json',{'name':'奈法利安崛起！'}),
}
for res,(rel,tr) in runs.items():
 d=load('/tmp/s080/res/'+res);d['name']=tr['name']
 if 'chapters' in tr:
  assert len(d['chapters'])==len(tr['chapters'])
  for c,zh in zip(d['chapters'],tr['chapters']):c['name']=zh
 if 'chooserTitle' in tr:
  d['client']['chooserTitle']=tr['chooserTitle'];d['client']['chooserDescription']=tr['chooserDescription'];d['client']['completeBanner']=tr['completeBanner']
 save(d,f'{OUT}/{rel}');stats['runs_translated']+=1
# Tombs loot buckets + boss names + coop seats
buckets=load('/tmp/s080/res/SoloStone.Tombs.loot-bundles.json')
bzh=load('/tmp/s080/bucket_names_zh.json')
for b in buckets:
 if b['name'] in bzh:b['name']=bzh[b['name']];stats['bucket_names']+=1
save(buckets,f'{OUT}/runs/tombs-loot-bundles.json')
boss=load('/tmp/s080/res/SoloStone.Tombs.boss-decks.json')
facts_zh=load(f'{OUT}/facts/facts_zh.json')
zhid2={c['id']:c['name'] for c in facts_zh['cards']};zhid2.update({c['id']:c['name'] for c in facts_zh['overlay']['cards']})
def fix_names(o):
 if isinstance(o,dict):
  if 'id' in o and 'name' in o and o['id'] in zhid2:o['name']=zhid2[o['id']];stats['boss_names']+=1
  for v in o.values():fix_names(v)
 elif isinstance(o,list):
  for v in o:fix_names(v)
fix_names(boss);save(boss,f'{OUT}/runs/tombs-boss-decks.json')
coop=load(f'{OUT}/runs/nefarian-rises-v1.json')
seat_zh={'Anduin':'安度因','Morgl':'摩戈尔'}
for seat in coop.get('seats',[]):
 if seat.get('name') in seat_zh:seat['name']=seat_zh[seat['name']];stats['coop_seats']+=1
save(coop,f'{OUT}/runs/nefarian-rises-v1.json')
print(stats)
