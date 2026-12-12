# -*- coding: utf-8 -*-
"""把 ROUND5 合并进 patch_spec.json（按 dump 下标 + 原文双重校验）。"""
import json, os, sys
HERE=os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0,os.path.join(HERE,'..'))
from zh_ui_round5 import ROUND5

def main():
    import argparse
    ap=argparse.ArgumentParser()
    ap.add_argument('--dump',default='work/en060.json')
    ap.add_argument('--spec',default='patch_spec.json')
    ap.add_argument('--dry-run',action='store_true')
    a=ap.parse_args()
    dump=json.load(open(a.dump,encoding='utf-8'))
    spec=json.load(open(a.spec,encoding='utf-8'))
    methods=dump['methods']
    index={}
    for i,m in enumerate(methods):
        index.setdefault((m['type'],m['name']),[]).append(i)
    sm=spec['methodReplacements']
    added=0; problems=[]
    for typ,name,si,en,zh in ROUND5:
        hits=index.get((typ,name),[])
        matched=[mi for mi in hits if si<len(methods[mi]['strs']) and methods[mi]['strs'][si]==en]
        if not matched:
            actual=[methods[mi]['strs'][si] if si<len(methods[mi]['strs']) else None for mi in hits]
            problems.append('未匹配 %s.%s[%d] 期望 %r，实际 %r'%(typ,name,si,en,actual))
            continue
        for mi in matched:
            bucket=sm.setdefault(str(mi),{})
            if str(si) in bucket:
                if bucket[str(si)]!=zh:
                    problems.append('冲突 %s.%s[%d]: 已有 %r，新译 %r'%(typ,name,si,bucket[str(si)],zh))
                continue
            bucket[str(si)]=zh; added+=1
    print('新增 %d 条' % added)
    if problems:
        print('问题 %d 条:'%len(problems))
        for p in problems: print('  -',p)
    if not a.dry_run:
        json.dump(spec,open(a.spec,'w',encoding='utf-8'),ensure_ascii=False,indent=1)
        print('已写入',a.spec)
    return 1 if problems else 0

if __name__=='__main__':
    sys.exit(main())
