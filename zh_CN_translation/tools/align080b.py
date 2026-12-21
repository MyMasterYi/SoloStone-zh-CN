#!/usr/bin/env python3
# 位置级迁移: 旧方法 -> 新方法(签名/规范化/类型+名) 后用序列对齐映射 ldstr 位置, 保留同原文不同译文语境
import json, collections, re, difflib
def load(p):
    with open(p,encoding='utf-8-sig') as f:return json.load(f)
d07=load('/tmp/s070/dump/plugin.json'); d08=load('/tmp/s080/dump/plugin.json')
spec=load('/home/hatch/workspace/goals/solostone/files/repo-v2.14/zh_CN_translation/patch_spec_070.json')
m07,m08=d07['methods'],d08['methods']
def norm(full):
    s=re.sub(r'b__\d+_\d+','b__N',full); s=re.sub(r'DisplayClass\d+_\d+','DisplayClassN',s)
    s=re.sub(r'<[^>]+>d__\d+','<SM>d',s); return s
def tm(full):
    m=re.match(r'.*?\s(.+?)::([^(]+)\(',full); return (m.group(1),m.group(2)) if m else (full,'')
by_full=collections.defaultdict(list); by_norm=collections.defaultdict(list); by_tm=collections.defaultdict(list)
for i,m in enumerate(m08):
    by_full[m['full']].append(i); by_norm[norm(m['full'])].append(i); by_tm[tm(m['full'])].append(i)
ui_en=load('/tmp/s080/res/SoloStone.Ui.enUS.json'); ui_vals=list(ui_en.values()); ui_set=set(ui_vals)
new_reps={}; new_orig={}; stats=collections.Counter(); lost=[]; conflicts=[]
for mi_s,reps in spec['methodReplacements'].items():
    mi=int(mi_s); old=m07[mi]
    idxs=by_full.get(old['full']) or by_norm.get(norm(old['full'])) or by_tm.get(tm(old['full'])) or []
    # choose candidate with best string-sequence similarity
    best=None; bestmap={}
    for i in idxs:
        sm=difflib.SequenceMatcher(a=old['strs'],b=m08[i]['strs'],autojunk=False)
        mp={}
        for tag,a0,a1,b0,b1 in sm.get_opcodes():
            if tag=='equal':
                for k in range(a1-a0): mp[a0+k]=b0+k
        score=sum(1 for p in reps if int(p) in mp)
        if best is None or score>best[0]: best=(score,i); bestmap=mp
    for pos_s,zh in reps.items():
        pos=int(pos_s); en=old['strs'][pos]
        assert en==spec['originals'][mi_s][pos_s]
        if best and pos in bestmap:
            i=best[1]; np=bestmap[pos]
            assert m08[i]['strs'][np]==en
            if np in new_reps.get(i,{}) and new_reps[i][np]!=zh:
                conflicts.append((m08[i]['full'],en,new_reps[i][np],zh))
            new_reps.setdefault(i,{})[np]=zh; new_orig.setdefault(i,{})[np]=en
            stats['migrated_places']+=1
        else:
            # fallback: exact en search in candidate methods (unique position only)
            hits=[(i,p) for i in idxs for p,s in enumerate(m08[i]['strs']) if s==en]
            if len(hits)==1:
                i,np=hits[0]; new_reps.setdefault(i,{})[np]=zh; new_orig.setdefault(i,{})[np]=en
                stats['migrated_fallback_unique']+=1
            else:
                why='covered_by_upstream_ui' if (en in ui_set or any(en in v for v in ui_vals if len(v)<500)) else 'changed_or_gone'
                stats[why]+=1; lost.append({'full':old['full'],'pos':pos,'en':en,'zh':zh,'why':why,'method_exists':bool(idxs),'hits':len(hits)})
gmap=spec['globalReplacements']
out={'note':'0.8.0 迁移版: methodReplacements 键为 plugin-0.8.0 dump 的 methods 下标; 由 align080.py 位置级迁移自 0.7 v2.14 spec',
 'methodReplacements':{str(i):{str(p):zh for p,zh in sorted(r.items())} for i,r in sorted(new_reps.items())},
 'globalReplacements':gmap,
 'originals':{str(i):{str(p):en for p,en in sorted(r.items())} for i,r in sorted(new_orig.items())}}
json.dump(out,open('/tmp/s080/patch_spec_080_migrated.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
json.dump({'stats':dict(stats),'lost':lost,'conflicts':conflicts,
 'methods':len(new_reps),'places':sum(len(v) for v in new_reps.values())},
 open('/tmp/s080/align_report_b.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
print(stats,'methods',len(new_reps),'places',sum(len(v) for v in new_reps.values()),'conflicts',conflicts)
for x in lost: print('LOST',x)
