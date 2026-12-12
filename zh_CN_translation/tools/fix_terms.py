# -*- coding: utf-8 -*-
"""按《炉石传说》官方简体中文译名，统一修正自定义数据文件里的专有名词与关键词。

背景：早期译文有若干凭音直译 / 用词不统一的地方，例如
  Herald  -> 信使      （官方关键词「兆示」）
  Raza    -> 拉扎      （官方「拉兹」）
  Merithra-> 梅莉瑟拉   （官方「麦琳瑟拉」）
  M.O.T.H.E.R. -> 母亲  （官方「纯净圣母」）
  Aya     -> 阿雅      （官方「艾雅」）
  Elise   -> 伊莉丝     （官方「伊莉斯」）
  Magmaw  -> 玛格玛    （官方「熔喉」）
  Leyline -> 地脉/灵脉  （官方「魔网」）
  Lie in Wait -> 静候其变/守株待兔（官方「暗中设伏」）
  Slice and Dice -> 斩切（官方「随缘刀法」）
  Dark Gift -> 暗影赠礼/暗影赐福（官方「黑暗之赐」）
  Wilted Shadow -> 凋零暗影/枯萎暗影（官方「枯萎之影」）

校准依据：data_060/facts/facts_zh.json 里的官方 zhCN 卡名（不修改该文件），
以及 HearthstoneJSON 官方 enUS/zhCN 交叉表 en2zh_names.json。

作用范围（只改展示文案，不动逻辑 / id / 卡牌数据）：
  shop/recipes-v1.json   name, archetype, preview
  shop/catalog-v1.json   Description 等文本
  npc/decks-v1.json      name
  npc/classic-decks-v1.json  name
  npc/notables-v1.json   name / title 等文本
  npc/personalities-v1.json  文本

用法：
  python tools/fix_terms.py --dry-run
  python tools/fix_terms.py
"""
import argparse
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data_060")

TARGETS = [
    os.path.join(DATA, "shop", "recipes-v1.json"),
    os.path.join(DATA, "shop", "catalog-v1.json"),
    os.path.join(DATA, "npc", "decks-v1.json"),
    os.path.join(DATA, "npc", "classic-decks-v1.json"),
    os.path.join(DATA, "npc", "notables-v1.json"),
    os.path.join(DATA, "npc", "personalities-v1.json"),
]

# (正则, 替换, 说明)；顺序 = 先长后短，先具体后笼统
# 用「后顾/先行」保护，避免把已经正确的词再改一遍
TERMS = [
    # ---- 组合词，必须先于单个专名处理
    (r"泽信使", "兹伊兆示", "Mug'Zee Herald"),
    (r"泽萨满", "兹伊萨满", "Mug'Zee"),
    (r"把泽的", "把兹伊的", "Mug'Zee"),
    (r"大杯萨满", "穆格·兹伊萨满", "Mug = 角色名穆格·兹伊，非「大杯」"),
    (r"大杯", "穆格·兹伊", "Mug = 穆格·兹伊"),
    (r"恐龙术", "恐龙学", "Dinomancy = 恐龙学"),
    (r"玛格玛", "熔喉", "Magmaw = 熔喉"),
    (r"母亲猎", "纯净圣母猎", "M.O.T.H.E.R. = 纯净圣母"),
    (r"凯罗斯之卵", "凯洛斯的蛋", "The Egg of Khelos"),
    (r"凯洛斯之卵", "凯洛斯的蛋", "The Egg of Khelos"),

    # ---- 人物 / 地名
    (r"梅莉瑟拉", "麦琳瑟拉", "Merithra"),
    (r"阿扎琳娜", "阿扎莉娜", "Azalina"),
    (r"阿伽玛甘", "阿迦玛甘", "Agamaggan"),
    (r"布洛克斯(?!加)", "布洛克斯加", "Broxigar"),
    (r"戈弗雷", "高弗雷", "Godfrey"),
    (r"迪欧斯", "戴欧斯", "Deios"),
    (r"凯罗斯", "凯洛斯", "Khelos"),
    (r"赫伦(?!恩)", "赫雷恩", "Herenn"),
    (r"拉扎(?!兹)", "拉兹", "Raza"),
    (r"阿雅", "艾雅", "Aya"),
    (r"伊莉丝", "伊莉斯", "Elise"),
    (r"沃尔(?!特|顿|夫)", "瓦洛", "Wallow"),
    (r"雷思", "瑞亚丝塔萨", "Rheastrasza"),
    (r"比格尔斯沃斯", "比格沃斯", "Bigglesworth"),

    # ---- 关键词 / 机制
    (r"信使", "兆示", "Herald = 兆示"),
    (r"岩浆", "熔岩", "Magma = 熔岩"),
    (r"地脉", "魔网", "Leyline = 魔网"),
    (r"灵脉", "魔网", "Leyline = 魔网"),
    (r"静候其变", "暗中设伏", "Lie in Wait"),
    (r"守株待兔", "暗中设伏", "Lie in Wait"),
    (r"斩切", "随缘刀法", "Slice and Dice"),
    (r"暗影赠礼", "黑暗之赐", "Dark Gift"),
    (r"暗影赐福", "黑暗之赐", "Dark Gift"),
    (r"凋零暗影", "枯萎之影", "Wilted Shadow"),
    (r"枯萎暗影", "枯萎之影", "Wilted Shadow"),
    (r"红玉圣所", "红玉圣殿", "Ruby Sanctum"),
    (r"多年生", "累世", "Perennial"),
    (r"邪派", "邪恶", "Unholy"),
    (r"占卜师", "预言师", "Soothsayer"),
    (r"绊线", "绊索", "Tripwire"),
    (r"梦境之麦琳瑟拉", "梦境之龙麦琳瑟拉", "Merithra of the Dream"),
    (r"时光领主(?=戴欧斯)", "时空领主", "Chrono-Lord Deios"),

    # ---- 卡名与官方不一致（第四版截图复盘时逐条比对 en2zh_names.json 发现）
    (r"陨坑的妮芮", "环形山的尼利", "Niri of the Crater"),
    (r"莲花帮头目艾雅", "艾雅，玉莲帮主", "Aya, Lotus Kingpin"),
    (r"世界破坏者死亡之翼", "灭世者死亡之翼", "Deathwing, Worldbreaker"),
    (r"骨寒剑龙", "寒骨剑龙", "Bonechill Stegodon"),
    (r"涌动亡魂", "时流亡魂", "Flux Revenant"),
    (r"余烬之刃", "燃薪之剑", "Cindersword"),
    (r"土灵幼龙", "土石幼龙", "Earthen Drake"),
    (r"墓穴之力", "墓地之力", "Grave Strength"),
    (r"无限之手", "无穷之手", "Hand of Infinity"),
    (r"血帆海盗", "血帆袭击者", "Bloodsail Raider"),
    (r"虚空之魂", "虚空灵魂", "Void Soul"),
    (r"神圣麦迪文", "圣者麦迪文", "Medivh the Hallowed"),
    (r"盗时者拉法姆", "时空大盗拉法姆", "Timethief Rafaam"),
    (r"「湮灭」", "「毁灭」", "Annihilation"),
    (r"监狱法力风暴", "米尔牢斯·法力风暴", "Jailhouse Manastorm"),
    (r"走私魔杖", "私藏魔杖", "Contraband Wands"),
    (r"贝娅特丽克丝", "碧阿崔克丝", "Beatrix"),
    (r"「传送门传说」", "「时空之门的故事」", "Story of the Waygate"),
]

# 卡组名要写进存档、在卡组列表里当标题，所以补全职业全名；简称留给 archetype
NAME_OVERRIDE = {
    # 商店配方
    "egg-death-knight":                 "蛋死亡骑士",
    "dragon-hunter":                    "龙猎人",
    "tripwire-hunter":                  "绊索猎人",
    "companion-hunter":                 "伙伴猎人",
    "magma-hound-hunter":              "熔岩猎犬猎人",
    "food-chain-quest-hunter":          "食物链任务猎人",
    "egg-warlock":                      "蛋术士",
    "khelos-egg-warrior":               "凯洛斯的蛋战士",
    "spell-damage-burn-warrior":        "法伤直伤战士",
    "gladiator-recruit-warrior":        "角斗士招募战",
    "casino-mage":                      "赌场法师",
    "imbue-mage":                       "灌注法师",
    "leyline-mage":                     "魔网法师",
    # 同名的 NPC 配方卡组
    "npc-recipe-egg-death-knight":      "蛋死亡骑士",
    "npc-recipe-dragon-hunter":         "龙猎人",
    "npc-recipe-tripwire-hunter":       "绊索猎人",
    "npc-recipe-magma-hound-hunter":    "熔岩猎犬猎人",
    "npc-recipe-food-chain-quest-hunter": "食物链任务猎人",
    "npc-recipe-egg-warlock":           "蛋术士",
    "npc-recipe-khelos-egg-warrior":    "凯洛斯的蛋战士",
    "npc-recipe-spell-damage-burn-warrior": "法伤直伤战士",
    "npc-recipe-gladiator-recruit-warrior": "角斗士招募战",
    "npc-recipe-casino-mage":           "赌场法师",
    "npc-recipe-imbue-mage":            "灌注法师",
    "npc-recipe-leyline-mage":          "魔网法师",
    "npc-companion-hunter":             "伙伴猎人",
    "npc-warrior-logosh":               "鲜血斗士洛戈什战士",
    # 其余 NPC 卡组：补全职业，顺带修正简称写法
    "npc-hunter-magmaw":                "巨型熔喉猎人",
    "npc-mage-leyline":                 "魔网法术法师",
    "npc-paladin-egg":                  "凯洛斯的蛋圣骑士",
    "npc-priest-egg":                   "凯洛斯的蛋牧师",
    "npc-warrior-egg":                  "凯洛斯的蛋战士",
    "khelos-egg-priest":                "凯洛斯的蛋牧师",
}

# 配方简称（archetype 列）同步到官方叫法
ARCH_OVERRIDE = {
    "herald-death-knight":              "兆示DK",
    "deathrattle-herald-demon-hunter":  "亡语兆示瞎",
    "sneaky-herald-rogue":              "潜行兆示贼",
    "zee-herald-shaman":                "兹伊兆示萨",
    "herald-warlock":                   "兆示术",
    "herald-shaman":                    "兆示萨",
    "raza-demon-hunter":                "缚链者拉兹瞎",
    "deios-mother-hunter":              "纯净圣母OTK猎",
    "magmaw-dinomancy-hunter":          "熔喉恐龙学猎",
    "leyline-mage":                     "魔网法",
    "lie-in-wait-quest-rogue":          "暗中设伏任务贼",
    "slice-and-dice-otk-rogue":         "随缘刀法OTK贼",
    "dark-gift-rogue":                  "黑暗之赐贼",
    "wilted-shadow-otk-priest":         "枯萎之影OTK牧",
    "unholy-death-knight":              "邪恶DK",
    "perennial-aggro-demon-hunter":     "累世快攻瞎",
    "tripwire-hunter":                  "绊索猎",
    "ruby-sanctum-priest":              "红玉圣殿牧",
    "prepare-soothsayer-priest":        "预言师牧",
    "elise-rogue":                      "伊莉斯贼",
    "kelos-egg-priest":                 "蛋牧",
    "khelos-egg-priest":                "蛋牧",
}

COMPILED = [(re.compile(p), r, why) for p, r, why in TERMS]


def fix_text(s):
    if not isinstance(s, str) or not s:
        return s, []
    notes = []
    for rx, rep, why in COMPILED:
        new = rx.sub(rep, s)
        if new != s:
            notes.append((s, new, why))
            s = new
    return s, notes


def walk(node, path, hits, is_name_field=False):
    """递归替换所有字符串；记录命中。"""
    if isinstance(node, dict):
        for k, v in node.items():
            kid = node.get("id") or node.get("Id")
            if isinstance(v, str):
                new, notes = fix_text(v)
                if notes:
                    for old, after, why in notes:
                        hits.append((path, kid, k, old, after, why))
                    node[k] = new
            else:
                walk(v, path, hits)
    elif isinstance(node, list):
        for v in node:
            walk(v, path, hits)


def apply_overrides(node, hits):
    """按 id 补全卡组名 / 简称。"""
    if isinstance(node, dict):
        nid = node.get("id") or node.get("Id")
        if nid:
            n = NAME_OVERRIDE.get(nid)
            if n and node.get("name") != n:
                hits.append(("<name>", nid, "name", node.get("name"), n, "职业全名"))
                node["name"] = n
            a = ARCH_OVERRIDE.get(nid)
            if a and node.get("archetype") != a:
                hits.append(("<arch>", nid, "archetype", node.get("archetype"), a, "官方简称"))
                node["archetype"] = a
        for v in node.values():
            if isinstance(v, (dict, list)):
                apply_overrides(v, hits)
    elif isinstance(node, list):
        for v in node:
            if isinstance(v, (dict, list)):
                apply_overrides(v, hits)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    total = 0
    for path in TARGETS:
        if not os.path.exists(path):
            continue
        raw = open(path, encoding="utf-8").read()
        data = json.loads(raw)
        hits = []
        walk(data, os.path.basename(path), hits)
        apply_overrides(data, hits)
        if not hits:
            continue
        print("\n### %s  命中 %d 处" % (os.path.basename(path), len(hits)))
        for where, kid, field, old, new, why in hits[:400]:
            print("   %-40s %-24s %-10s %r -> %r   (%s)"
                  % (kid or "-", where if where != "<name>" and where != "<arch>" else where,
                     field, old, new, why))
        total += len(hits)
        if not args.dry_run:
            out = json.dumps(data, ensure_ascii=False, indent=1)
            open(path, "w", encoding="utf-8").write(out)
            print("   -> 已写入", path)

    print("\n合计 %d 处%s" % (total, "（dry-run，未写入）" if args.dry_run else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
