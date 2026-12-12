# -*- coding: utf-8 -*-
"""按炉石官方简体中文译名修正配方（商店卡组）名称。

问题来源：早期译文里有几处专有名词凭音直译或用词不统一，例如
  Raza -> 拉扎（官方「拉兹」）、Merithra -> 梅莉瑟拉（官方「麦琳瑟拉」）
  Herald -> 信使（该扩展关键词官方「兆示」）、M.O.T.H.E.R. -> 母亲（官方「纯净圣母」）
  Aya -> 阿雅（官方「艾雅」）、Elise -> 伊莉斯（官方「伊莉丝」）
本脚本只改 data_060/shop/recipes-v1.json 的 name / archetype，不动卡牌与逻辑。

用法：python tools/fix_recipe_names.py [--dry-run]
"""
import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
TARGET = os.path.join(ROOT, "data_060", "shop", "recipes-v1.json")

# id -> (新的 name, 新的 archetype)；None 表示不改
FIX = {
    # ---- Herald：该扩展关键词官方译作「兆示」，原来译成「信使」
    "herald-death-knight":              ("兆示死亡骑士", "兆示DK"),
    "deathrattle-herald-demon-hunter":  ("亡语兆示恶魔猎手", "亡语兆示瞎"),
    "sneaky-herald-rogue":              ("潜行兆示盗贼", "潜行兆示贼"),
    "zee-herald-shaman":                ("兹伊兆示萨满", "兹伊兆示萨"),
    "herald-warlock":                   ("兆示术士", "兆示术"),
    "herald-shaman":                    ("兆示萨满", "兆示萨"),

    # ---- 专有名词按官方卡名
    "raza-demon-hunter":                ("拉兹恶魔猎手", "缚链者拉兹瞎"),
    "merithra-druid":                   ("麦琳瑟拉德鲁伊", "跳费龙德"),
    "deios-mother-hunter":              ("戴欧斯纯净圣母猎", "纯净圣母OTK猎"),
    "khelos-egg-priest":                ("凯洛斯之卵牧师", "蛋牧"),
    "khelos-egg-warrior":               ("凯洛斯之卵战士", "蛋战"),
    "stegodon-herenn-death-knight":     ("剑龙赫雷恩死亡骑士", "剑龙赫雷恩DK"),
    "aya-coin-rogue":                   ("艾雅硬币盗贼", "艾雅贼"),
    "elise-rogue":                      ("伊莉丝盗贼", "伊莉丝贼"),
    "azalina-thief-priest":             ("阿扎莉娜偷牌牧师", "剽窃牧"),
    "agamaggan-warlock":                ("阿迦玛甘术士", "阿迦玛甘术"),
    "magmaw-dinomancy-hunter":          ("熔喉恐龙学猎", "熔喉恐龙学猎"),
    "mug-shaman":                       ("穆格·兹伊萨满", "穆格·兹伊萨"),
    "ruby-sanctum-priest":              ("红玉圣殿牧师", "红玉圣殿牧"),

    # ---- 关键词按官方译名
    "perennial-aggro-demon-hunter":     ("累世快攻恶魔猎手", "累世快攻瞎"),
    "lie-in-wait-quest-rogue":          ("暗中设伏任务盗贼", "暗中设伏任务贼"),
    "slice-and-dice-otk-rogue":         ("随缘刀法 OTK 盗贼", "随缘刀法OTK贼"),
    "dark-gift-rogue":                  ("黑暗之赐盗贼", "黑暗之赐贼"),
    "wilted-shadow-otk-priest":         ("枯萎之影 OTK 牧师", "枯萎之影OTK牧"),
    "leyline-mage":                     ("魔网法师", "魔网法"),
    "prepare-soothsayer-priest":        ("准备预言师牧师", "预言师牧"),
    "tripwire-hunter":                  ("绊索猎人", "绊索猎"),
    "unholy-death-knight":              ("邪恶死亡骑士", "邪恶DK"),

    # ---- 补全职业全名（卡组名要写存档，简称留给 archetype）
    "casino-mage":                      ("赌场法师", "托奇法"),
    "imbue-mage":                       ("灌注法师", "灌注法"),
    "gladiator-recruit-warrior":        ("角斗士招募战", "角斗士新兵战"),
    "spell-damage-burn-warrior":        ("法伤直伤战士", "法伤直伤战"),
    "food-chain-quest-hunter":          ("食物链任务猎人", "食物链任务猎"),
    "companion-hunter":                 ("伙伴猎人", "伙伴猎"),
    "dragon-hunter":                    ("龙猎人", "龙猎"),
    "magma-hound-hunter":               ("熔岩猎犬猎人", "熔岩猎犬猎"),
    "egg-death-knight":                 ("蛋死亡骑士", "蛋DK"),
    "egg-warlock":                      ("蛋术士", "蛋术"),
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    data = json.load(open(TARGET, encoding="utf-8"))
    changed = 0
    for row in data["recipes"]:
        fix = FIX.get(row["id"])
        if not fix:
            continue
        name, arch = fix
        if row.get("name") != name or row.get("archetype") != arch:
            print("  %-34s %r -> %r | %r -> %r"
                  % (row["id"], row.get("name"), name, row.get("archetype"), arch))
            row["name"] = name
            row["archetype"] = arch
            changed += 1

    print("修正 %d 条（共 %d 条配方）" % (changed, len(data["recipes"])))
    if not args.dry_run and changed:
        json.dump(data, open(TARGET, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print("已写入", TARGET)
    elif args.dry_run:
        print("(dry-run，未写入)")


if __name__ == "__main__":
    main()
