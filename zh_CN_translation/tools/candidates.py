#!/usr/bin/env python3
import json,collections,re
def load(p):
 with open(p,encoding='utf-8-sig') as f:return json.load(f)
d07=load('/tmp/s070/dump/plugin.json');d08=load('/tmp/s080/dump/plugin.json')
spec=load('/home/hatch/workspace/goals/solostone/files/repo-v2.14/zh_CN_translation/patch_spec_070.json')
m07,m08=d07['methods'],d08['methods']
# translation memory en->set zh
tm=collections.defaultdict(set)
for mi,reps in spec['methodReplacements'].items():
 for pos,zh in reps.items(): tm[spec['originals'][mi][pos]].add(zh)
for en,zh in spec['globalReplacements'].items(): tm[en].add(zh)
ui_en=load('/tmp/s080/res/SoloStone.Ui.enUS.json')
ui_keys=set(ui_en); ui_vals=set(ui_en.values())
fulls07={m['full'] for m in m07}
byfull07={}
for m in m07: byfull07.setdefault(m['full'],m)
cands=[]; stats=collections.Counter()
for i,m in enumerate(m08):
    if m['full'] not in fulls07:
        positions=list(range(len(m['strs']))); kind='new_method'
    elif m['strs']!=byfull07[m['full']]['strs']:
        # added positions via sequence alignment: positions in 08 not equal-mapped
        import difflib
        sm=difflib.SequenceMatcher(a=byfull07[m['full']]['strs'],b=m['strs'],autojunk=False)
        mapped=set()
        for tag,a0,a1,b0,b1 in sm.get_opcodes():
            if tag=='equal': mapped.update(range(b0,b1))
        positions=[p for p in range(len(m['strs'])) if p not in mapped]; kind='changed_method'
        if not positions: continue
    else: continue
    for pos in positions:
        s=m['strs'][pos]; stats['total']+=1
        if s in tm and len(tm[s])==1:
            stats['tm_exact']+=1; continue
        if s in ui_keys: stats['ui_key']+=1; continue
        if s in ui_vals: stats['ui_value_covered']+=1; continue
        cands.append({'idx':i,'pos':pos,'en':s,'full':m['full'],'kind':kind,
                      'tm':sorted(tm.get(s,[]))})
        stats['candidate']+=1
json.dump(cands,open('/tmp/s080/candidates.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
print(stats)
def typ(full):
 mm=re.match(r'.*?\s(.+?)::',full); return mm.group(1).split('/')[0] if mm else full
c=collections.Counter(typ(x['full']) for x in cands)
for k,v in c.most_common(): print(k,v)
# sample heuristics counts
def likely_internal(s):
 return bool(re.fullmatch(r'[a-z0-9_\-./:\\]+',s)) or s in ('',' ','\n')
print('likely_internal',sum(1 for x in cands if likely_internal(x['en'])))
print('with_space_or_punct_sentence',sum(1 for x in cands if ' ' in x['en'].strip()))
