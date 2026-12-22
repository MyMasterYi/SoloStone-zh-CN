#!/usr/bin/env python3
# 迁移工具（0.8.0->0.8.1 一次性）：路径为构建机本地路径，重跑前按注释改 W/ZH_OLD/OUT。
import json, collections, re, os
W=os.path.expanduser('~/workspace/goals/solostone/hidden_files/work081')
def load(p):
    with open(p,encoding='utf-8-sig') as f:return json.load(f)
d_old=load('/tmp/dump-plugin-080.json'); d_new=load('/tmp/dump-plugin-081.json')
spec=load(os.path.expanduser('~/workspace/goals/solostone/files/repo-v3.1/zh_CN_translation/patch_spec_080.json'))
m_old,m_new=d_old['methods'],d_new['methods']
mem={}; conflicts=[]
for mi_s,reps in spec['methodReplacements'].items():
    mi=int(mi_s); method=m_old[mi]
    for pos_s,zh in reps.items():
        pos=int(pos_s); en=method['strs'][pos]
        assert en==spec['originals'][mi_s][pos_s],(mi,pos)
        key=(method['full'],en)
        if key in mem and mem[key]!=zh: conflicts.append((method['full'],en,mem[key],zh))
        mem[key]=zh
def norm(full):
    s=re.sub(r'b__\d+_\d+','b__N',full); s=re.sub(r'DisplayClass\d+_\d+','DisplayClassN',s)
    s=re.sub(r'<[^>]+>d__\d+','<SM>d',s); return s
def tm(full):
    m=re.match(r'.*?\s(.+?)::([^(]+)\(',full); return (m.group(1),m.group(2)) if m else (full,'')
by_full=collections.defaultdict(list); by_norm=collections.defaultdict(list); by_tm=collections.defaultdict(list)
for i,m in enumerate(m_new):
    by_full[m['full']].append(i); by_norm[norm(m['full'])].append(i); by_tm[tm(m['full'])].append(i)
ui_en=load(f'{W}/res081/SoloStone.Ui.enUS.json'); ui_zh=load(f'{W}/res081/SoloStone.Ui.zhCN.json')
ui_vals=list(ui_en.values()); ui_set=set(ui_vals)
new_reps={}; new_orig={}; stats=collections.Counter(); lost=[]
# 位置直拷优先：方法签名唯一且字符串序列与旧版完全一致时按原位置复制
# （同方法同原文不同译文的 5 处靠位置区分，mem 键会覆盖）
direct_done=set()
for mi_s,reps in spec['methodReplacements'].items():
    mi=int(mi_s); method=m_old[mi]
    idxs=by_full.get(method['full'],[])
    if len(idxs)==1 and m_new[idxs[0]]['strs']==method['strs']:
        i=idxs[0]
        for pos_s,zh in reps.items():
            pos=int(pos_s)
            new_reps.setdefault(i,{})[pos]=zh; new_orig.setdefault(i,{})[pos]=method['strs'][pos]
            direct_done.add((method['full'],method['strs'][pos],zh))
        stats['direct_methods']+=1; stats['direct_places']+=len(reps)
for (full,en),zh in mem.items():
    if (full,en,zh) in direct_done: continue
    idxs=by_full.get(full) or by_norm.get(norm(full)) or by_tm.get(tm(full)) or []
    how='full' if by_full.get(full) else ('norm' if by_norm.get(norm(full)) else 'tm')
    placed=0
    for i in idxs:
        for pos,s in enumerate(m_new[i]['strs']):
            if s==en:
                if pos in new_reps.get(i,{}) and new_reps[i][pos]!=zh:
                    conflicts.append((m_new[i]['full'],en,new_reps[i][pos],zh))
                new_reps.setdefault(i,{})[pos]=zh; new_orig.setdefault(i,{})[pos]=en; placed+=1
    if placed: stats['migrated_entries']+=1; stats['migrated_places']+=placed; stats['via_'+how]+=1
    else:
        why='covered_by_upstream_ui' if (en in ui_set or any(en in v for v in ui_vals if len(v)<500)) else 'changed_or_gone'
        stats[why]+=1; lost.append({'full':full,'en':en,'zh':zh,'why':why,'method_exists':bool(idxs)})
out={'note':'0.8.1 迁移版: methodReplacements 键为 plugin-0.8.1 dump 的 methods 下标; 由 align081.py 按方法签名+原文从 0.8.0 v3.0.4 spec 迁移生成',
 'methodReplacements':{str(i):{str(p):zh for p,zh in sorted(r.items())} for i,r in sorted(new_reps.items())},
 'globalReplacements':spec['globalReplacements'],
 'originals':{str(i):{str(p):en for p,en in sorted(r.items())} for i,r in sorted(new_orig.items())}}
json.dump(out,open(f'{W}/patch_spec_081_migrated.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
def byfull(ms):
    d={}
    for m in ms: d.setdefault(m['full'],m)
    return d
b_old,b_new=byfull(m_old),byfull(m_new)
new_methods=[f for f in b_new if f not in b_old]
changed=[]
for f in b_new:
    if f in b_old and b_new[f]['strs']!=b_old[f]['strs']:
        old=collections.Counter(b_old[f]['strs']); new=collections.Counter(b_new[f]['strs'])
        added=list((new-old).elements()); removed=list((old-new).elements())
        if added or removed: changed.append({'full':f,'added':added,'removed':removed})
json.dump({'stats':dict(stats),'conflicts':conflicts,'lost':lost,
 'spec_methods':len(new_reps),'spec_places':sum(len(v) for v in new_reps.values()),
 'new_methods':[{'full':f,'strs':b_new[f]['strs']} for f in new_methods],'changed':changed},
 open(f'{W}/align081_report.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
print(dict(stats)); print('spec',len(new_reps),'methods',sum(len(v) for v in new_reps.values()),'places')
print('lost',len(lost),'conflicts',len(conflicts),'new_methods',len(new_methods),'changed',len(changed))
for x in lost: print('LOST',x['why'],x['method_exists'],x['full'][:100],'|',repr(x['en'][:100]),'->',x['zh'][:50])
for c in conflicts[:20]: print('CONFLICT',c)
