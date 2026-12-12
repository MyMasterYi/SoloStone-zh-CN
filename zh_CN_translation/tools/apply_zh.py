# -*- coding: utf-8 -*-
"""校验并应用 0.6.0 新增译文：生成最终 UI 映射 + 完整汉化数据文件。"""
import json, os, re, sys
# 工作目录：放 dump 产物 en060.json、ui_mapping.json 与 data060_zh/；默认本目录，可用环境变量覆盖
BASE = os.environ.get('SOLOSTONE_WORK', os.path.dirname(os.path.abspath(__file__)))
ZH_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE)
sys.path.insert(0, ZH_DIR)
from zh_060 import CATALOG_DESC_ZH, RECIPE_ZH, CLASSIC_DECK_NAME_ZH, UI_ZH

EN = json.load(open(os.path.join(BASE, 'en060.json'), encoding='utf-8'))
en_strs = set()
for m in EN['methods']:
    en_strs.update(m['strs'])

DATA = os.path.join(BASE, 'data060_zh')

# ---------------------------------------------------------------- 1. 校验 UI key
missing_ui = [k for k in UI_ZH if k not in en_strs]
print('UI_ZH 条目:', len(UI_ZH), ' 在 0.6 程序集中找不到:', len(missing_ui))
for k in missing_ui:
    print('   MISSING:', repr(k[:130]))

# ---------------------------------------------------------------- 2. 生成最终映射
base = json.load(open(os.path.join(BASE, 'ui_mapping.json'), encoding='utf-8'))
# 删除对齐误配：单独的英文句号被错配成一句完整中文
dangerous = [k for k, v in base.items() if len(k.strip()) <= 1 and re.search(r'[\u4e00-\u9fff]', v) and len(v) > 5]
for k in dangerous:
    print('剔除误配:', repr(k), '=>', repr(base.pop(k)[:50]))
# 方法对齐漏掉的 4 条
extra = {
    'Help': '帮助',
    "Show Opponents' Pets": '显示对手的宠物',
    'Not a Standard Deck': '不是标准卡组',
}
overlap = set(base) & set(UI_ZH)
print('新增译文与旧映射重叠:', len(overlap), '(以旧映射为准，避免覆盖既有译法)')
final = dict(base)
final.update({k: v for k, v in UI_ZH.items() if k in en_strs})
final.update({k: v for k, v in extra.items() if k in en_strs and k not in final})
json.dump(final, open(os.path.join(BASE, 'ui_mapping_060.json'), 'w', encoding='utf-8'),
          ensure_ascii=False, indent=1, sort_keys=True)
print('最终 UI 映射:', len(final), '条 ->', os.path.join(BASE, 'ui_mapping_060.json'))

# ---------------------------------------------------------------- 3. 应用数据译文
HAN = re.compile(r'[\u4e00-\u9fff]')

def load(rel): return json.load(open(os.path.join(DATA, rel), encoding='utf-8'))
def save(obj, rel):
    json.dump(obj, open(os.path.join(DATA, rel), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

cat = load('shop/catalog-v1.json')
n = 0
for p in cat['Products']:
    zh = CATALOG_DESC_ZH.get(p['Id'])
    if zh is None and p['Id'].startswith('deck-classic-'):
        rid = 'classic-' + p['Id'][len('deck-classic-'):]
        if rid in RECIPE_ZH:
            zh = '配方 + 缺少的经典卡牌：' + RECIPE_ZH[rid][0]
    if zh and not HAN.search(p.get('Description', '')):
        p['Description'] = zh
        n += 1
    elif zh and HAN.search(p.get('Description', '')):
        pass
save(cat, 'shop/catalog-v1.json')
print('catalog 新增描述汉化:', n)
miss = [k for k in CATALOG_DESC_ZH if not any(p['Id'] == k for p in cat['Products'])]
print('  CATALOG_DESC_ZH 中找不到对应商品:', miss)

rec = load('shop/recipes-v1.json')
n = 0
for r in rec['recipes']:
    t = RECIPE_ZH.get(r['id'])
    if not t: continue
    if not HAN.search(r.get('name', '')): r['name'] = t[0]
    if not HAN.search(r.get('archetype', '')): r['archetype'] = t[1]
    if isinstance(r.get('preview'), str) and not HAN.search(r['preview']): r['preview'] = t[2]
    n += 1
save(rec, 'shop/recipes-v1.json')
print('recipes 新增配方汉化:', n)
miss = [k for k in RECIPE_ZH if not any(r['id'] == k for r in rec['recipes'])]
print('  RECIPE_ZH 中找不到对应配方:', miss)

cd = load('npc/classic-decks-v1.json')
n = 0
for d in cd['decks']:
    zh = CLASSIC_DECK_NAME_ZH.get(d['id'])
    if zh and not HAN.search(d.get('name', '')):
        d['name'] = zh
        n += 1
save(cd, 'npc/classic-decks-v1.json')
print('classic-decks 卡组名汉化:', n)
miss = [k for k in CLASSIC_DECK_NAME_ZH if not any(d['id'] == k for d in cd['decks'])]
print('  CLASSIC_DECK_NAME_ZH 中找不到对应卡组:', miss)

# ---------------------------------------------------------------- 4. 数据文件残留英文检查
print('\n=== 汉化数据文件中残留的英文可见文本 ===')
for rel in ['shop/catalog-v1.json', 'shop/recipes-v1.json', 'npc/decks-v1.json',
            'npc/personalities-v1.json', 'npc/notables-v1.json', 'npc/classic-decks-v1.json']:
    obj = load(rel)
    found = []
    def scan(o, path=''):
        if isinstance(o, str):
            if not HAN.search(o) and re.search(r'[A-Za-z]{3,}\s+[A-Za-z]{3,}', o):
                found.append((path, o[:90]))
        elif isinstance(o, dict):
            for k, v in o.items(): scan(v, path + '/' + k)
        elif isinstance(o, list):
            for i, v in enumerate(o): scan(v, path + f'[{i}]')
    scan(obj)
    # 只报告显示文本字段
    show = [(p, v) for p, v in found if re.search(r'/(Description|name|archetype|label|blurb|bio)$', p)]
    print(f'  {rel}: 长英文串 {len(found)}，其中显示字段 {len(show)}')
    for p, v in show[:6]: print('     ', p, '=>', repr(v))
