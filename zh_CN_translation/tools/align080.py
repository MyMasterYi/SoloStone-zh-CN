#!/usr/bin/env python3
import json, collections, re
def load(p):
    with open(p,encoding='utf-8-sig') as f:return json.load(f)
d07=load('/tmp/s070/dump/plugin.json'); d08=load('/tmp/s080/dump/plugin.json')
spec=load('/home/hatch/workspace/goals/solostone/files/repo-v2.14/zh_CN_translation/patch_spec_070.json')
m07,m08=d07['methods'],d08['methods']
# memory (full,en)->zh, also verify originals
mem={}; conflicts=[]
for mi_s,reps in spec['methodReplacements'].items():
    mi=int(mi_s); method=m07[mi]
    for pos_s,zh in reps.items():
        pos=int(pos_s); en=method['strs'][pos]
        orig=spec['originals'][mi_s][pos_s]
        assert en==orig,(mi,pos,en,orig)
        key=(method['full'],en)
        if key in mem and mem[key]!=zh: conflicts.append((method['full'],en,mem[key],zh))
        mem[key]=zh
def norm(full):
    s=re.sub(r'b__\d+_\d+','b__N',full); s=re.sub(r'DisplayClass\d+_\d+','DisplayClassN',s)
    s=re.sub(r'<[^>]+>d__\d+','<SM>d',s); return s
def tm(full):
    m=re.match(r'.*?\s(.+?)::([^(]+)\(',full); return (m.group(1),m.group(2)) if m else (full,'')
by_full=collections.defaultdict(list); by_norm=collections.defaultdict(list); by_tm=collections.defaultdict(list)
for i,m in enumerate(m08):
    by_full[m['full']].append(i); by_norm[norm(m['full'])].append(i); by_tm[tm(m['full'])].append(i)
ui_en=load('/tmp/s080/res/SoloStone.Ui.enUS.json'); ui_zh=load('/tmp/s080/res/SoloStone.Ui.zhCN.json')
ui_vals=list(ui_en.values()); ui_set=set(ui_vals)
new_reps={}; new_orig={}; stats=collections.Counter(); lost=[]
for (full,en),zh in mem.items():
    idxs=by_full.get(full) or by_norm.get(norm(full)) or by_tm.get(tm(full)) or []
    placed=0; how='full' if by_full.get(full) else ('norm' if by_norm.get(norm(full)) else 'tm')
    for i in idxs:
        for pos,s in enumerate(m08[i]['strs']):
            if s==en:
                if pos in new_reps.get(i,{}):
                    if new_reps[i][pos]!=zh: conflicts.append((m08[i]['full'],en,new_reps[i][pos],zh))
                new_reps.setdefault(i,{})[pos]=zh; new_orig.setdefault(i,{})[pos]=en; placed+=1
    if placed: stats['migrated_entries']+=1; stats['migrated_places']+=placed; stats['via_'+how]+=1
    else:
        why='covered_by_upstream_ui' if (en in ui_set or any(en in v for v in ui_vals if len(v)<500)) else 'changed_or_gone'
        stats[why]+=1; lost.append({'full':full,'en':en,'zh':zh,'why':why,'method_exists':bool(idxs)})
# global
gmap=spec['globalReplacements']; gh07=collections.Counter(); gh08=collections.Counter(); gnew=[]
fulls07={m['full'] for m in m07}
replaced07={(int(mi),int(p)) for mi,r in spec['methodReplacements'].items() for p in r}
for i,m in enumerate(m07):
    for pos,s in enumerate(m['strs']):
        if (i,pos) not in replaced07 and s in gmap: gh07[s]+=1
for i,m in enumerate(m08):
    for pos,s in enumerate(m['strs']):
        if s in gmap and pos not in new_reps.get(i,{}):
            gh08[s]+=1
            if m['full'] not in fulls07: gnew.append({'full':m['full'],'en':s,'zh':gmap[s]})
out={'note':'0.8.0 迁移版: methodReplacements 键为 plugin-0.8.0 dump 的 methods 下标; 由 align080.py 按方法签名+原文从 0.7 v2.14 spec 迁移生成',
 'methodReplacements':{str(i):{str(p):zh for p,zh in sorted(r.items())} for i,r in sorted(new_reps.items())},
 'globalReplacements':gmap,
 'originals':{str(i):{str(p):en for p,en in sorted(r.items())} for i,r in sorted(new_orig.items())}}
json.dump(out,open('/tmp/s080/patch_spec_080_migrated.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
# new/changed methods strings inventory
# method identity full; strings multiset diff per full (first occurrence)
def byfull(ms):
    d={}
    for m in ms: d.setdefault(m['full'],m)
    return d
b07,b08=byfull(m07),byfull(m08)
new_methods=[f for f in b08 if f not in b07]
gone_methods=[f for f in b07 if f not in b08]
changed=[]
for f in b08:
    if f in b07 and b08[f]['strs']!=b07[f]['strs']:
        old=collections.Counter(b07[f]['strs']); new=collections.Counter(b08[f]['strs'])
        added=list((new-old).elements()); removed=list((old-new).elements())
        if added or removed: changed.append({'full':f,'added':added,'removed':removed})
report={'stats':dict(stats),'conflicts':conflicts,'lost':lost,
 'global_hits_07':sum(gh07.values()),'global_hits_08':sum(gh08.values()),
 'global_unused_08':[k for k in gmap if k not in gh08],'global_in_new_methods':gnew,
 'spec_methods':len(new_reps),'spec_places':sum(len(v) for v in new_reps.values()),
 'methods07':len(m07),'methods08':len(m08),'new_methods':len(new_methods),'gone_methods':len(gone_methods),
 'changed_methods':len(changed),'changed_added_strings':sum(len(c['added']) for c in changed),
 'new_method_strings':sum(len(b08[f]['strs']) for f in new_methods),
 'ui_en_keys':len(ui_en),'ui_zh_keys':len(ui_zh)}
json.dump(report,open('/tmp/s080/align_report.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
json.dump({'new_methods':[{'full':f,'strs':b08[f]['strs']} for f in new_methods],
 'changed':changed,'gone_methods':gone_methods},open('/tmp/s080/new_strings.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
print(json.dumps({k:v for k,v in report.items() if k not in('lost','conflicts','global_in_new_methods','global_unused_08')},ensure_ascii=False,indent=1))
print('lost',len(lost),'conflicts',len(conflicts),'global unused',len(report['global_unused_08']))
for x in lost[:40]: print('LOST',x['why'],x['method_exists'],x['full'][:90],'|',repr(x['en'][:80]),'->',x['zh'][:40])
