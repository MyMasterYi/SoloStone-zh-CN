# -*- coding: utf-8 -*-
"""把 SabberStoneCore 的 facts 卡牌库里的英文卡名替换为炉石官方简体中文名。

数据源：facts/violet-hold-2026-09.json（SoloStone 自己的快照）
       HearthstoneJSON zhCN（炉石官方简体中文卡名，社区标准提取）

只改 name 字段，其余（id/dbf/text/textHash/tags/overlay 结构）一字不动。
上游 engine/SabberStoneCore/src/Loader/PinnedClassicCatalog.cs 明确注释：
"Names come from the client locale and do not affect gameplay or the fingerprint."
所以卡名不参与逻辑与指纹校验。
"""
import json
import os
import sys

BASE = os.path.dirname(os.path.abspath(__file__))
SRC = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'upstream', 'facts', 'violet-hold-2026-09.json')
ZH = sys.argv[2] if len(sys.argv) > 2 else os.path.join(BASE, 'hsj_zhCN.json')
OUT = sys.argv[3] if len(sys.argv) > 3 else os.path.join(BASE, 'facts_zh.json')
MISS = os.path.join(BASE, 'facts_zh_missing.json')

# 少数 HearthstoneJSON 尚未收录、但玩家确实看得到的卡，手工补官方/通俗译名
MANUAL = {
    'AT_132_DRUID': '凶蛮变形', 'AT_132_HUNTER': '弩炮射击', 'AT_132_MAGE': '火焰冲击',
    'AT_132_PALADIN': '白银之手', 'AT_132_PRIEST': '治疗', 'AT_132_ROGUE': '淬毒匕首',
    'AT_132_SHAMAN': '图腾猛击', 'AT_132_WARLOCK': '灵魂榨取', 'AT_132_WARRIOR': '全副武装',
    'AT_132_DRUIDe': '凶蛮变形', 'AT_132_HUNTERe': '弩炮射击', 'AT_132_MAGEe': '火焰冲击',
    'AT_132_PALADINe': '白银之手', 'AT_132_PRIESTe': '治疗', 'AT_132_ROGUEe': '淬毒匕首',
    'AT_132_SHAMANe': '图腾猛击', 'AT_132_WARLOCKe': '灵魂榨取', 'AT_132_WARRIORe': '全副武装',
    'AT_045eee': '艾维娜的祝福',
}

# 酒馆战棋/乱斗/训练假人等非玩家卡：保留英文没有意义也没人看，但能补则补
KEEP_ENGLISH = set()


def main():
    src = json.load(open(SRC, encoding='utf-8'))
    zh = {}
    for row in json.load(open(ZH, encoding='utf-8')):
        name = row.get('name')
        if name:
            zh[row['id']] = name
    # 英文名 -> 中文名：解决 WE1_ 之类别名 id（同一张卡在不同 id 下）
    # 同名卡（青玉魔像各尺寸、重印卡）中文名一致，取首个即可
    by_en = json.load(open(os.path.join(BASE, 'en2zh_names.json'), encoding='utf-8'))

    stats = {'main': [0, 0], 'overlay': [0, 0]}
    missing = []

    def convert(rows, tag):
        for row in rows:
            cid = row.get('id') or row.get('Id')
            old = row.get('name')
            if old is None:
                continue
            stats[tag][1] += 1
            new = zh.get(cid) or by_en.get(old) or MANUAL.get(cid)
            if new:
                row['name'] = new
                stats[tag][0] += 1
            else:
                missing.append((tag, cid, old))

    convert(src['cards'], 'main')
    if isinstance(src.get('overlay'), dict):
        convert(src['overlay']['cards'], 'overlay')

    with open(OUT, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(src, f, ensure_ascii=False, separators=(',', ':'))

    json.dump([{'where': t, 'id': c, 'en': n} for t, c, n in missing],
              open(MISS, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

    print('主表   : %d/%d 已中文 (%.1f%%)' % (stats['main'][0], stats['main'][1],
                                            100.0 * stats['main'][0] / max(1, stats['main'][1])))
    print('overlay: %d/%d 已中文 (%.1f%%)' % (stats['overlay'][0], stats['overlay'][1],
                                             100.0 * stats['overlay'][0] / max(1, stats['overlay'][1])))
    print('未匹配 :', len(missing), '->', os.path.basename(MISS))
    print('输出   :', OUT, os.path.getsize(OUT), 'bytes')


if __name__ == '__main__':
    main()
