# -*- coding: utf-8 -*-
"""翻译 recipes-v1.json 里 72 套配方的 `preview` 字段（商店卡组详情面板的正文）。

这些是此前遗留未译的部分；游戏里点开任何一套配方，正文就是这一行。
卡名一律用官方简体中文译名（与 catalog Description 里已用的写法保持一致）。

用法：python tools/translate_previews.py [--dry-run]
"""
import argparse
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
TARGET = os.path.join(ROOT, "data_060", "shop", "recipes-v1.json")

PREVIEW = {
    "egg-death-knight":
        "靠反复死亡把凯洛斯的蛋孵出来。用锯骨巨魔把小随从换成卡牌，再反复触发已死随从的亡语。",
    "herald-death-knight":
        "一边复活邦桑迪，一边朝死亡之翼推进。治疗、尸体，加上哈斯克给的第二次生命，让对局一直续下去。",
    "void-demon-hunter":
        "用伊莉达·寻罪把牌库送进虚空，随后回收资源，让每个虚空灵魂都长成更大的恶魔。",
    "deathrattle-herald-demon-hunter":
        "铺出一条不断归来的亡语随从链。魔蝠召回地狱猎犬，而兆示卡牌强化艾萨拉和死亡之翼。",
    "attack-druid":
        "用英雄攻击把「污染厨房」养大，再把巨型召唤与德鲁伊的跳费、巨龙结合起来。",
    "merithra-druid":
        "跳费到梦境之龙麦琳瑟拉，撑过她带来的 25 点法力消耗，然后倾泻被减费的巨龙。",
    "tripwire-hunter":
        "用低费随从和风行者姐妹抢伤害。绊索在抽牌的同时不断补上直伤和新的野兽。",
    "dragon-hunter":
        "打出巨龙，把手里的石爪打击者与乌鳞斥候变成更大的龙。斥候既能当威胁，也能补一波爆发。",
    "burn-mage":
        "囤积低费法术、叠加法术伤害，再用私藏魔杖配合「时空之门的故事」打出一回合爆发。",
    "manastorm-mage":
        "米尔牢斯·法力风暴让每个法术都召唤一个随从。先活下来，再把解牌和生出的法术变成新场面。",
    "pure-paladin":
        "层层叠加圣盾与光环。碧阿崔克丝用指定的新兵填满牌库，格尔宾则把多张光环直接铺进场。",
    "infinity-paladin":
        "把「无穷之手」那把巨型武器的攻击力复制到血帆袭击者身上。审判能把袭击者的身材铺满一支随时能攻击的场面。",
    "equilibrium-quest-priest":
        "用神圣与暗影法术完成「寻求平衡」。给合并后的奖励贴上复生，再反复触发它的伤害亡语。",
    "medivh-imbue-priest":
        "用灌注升级英雄技能，靠治疗活下来，然后把圣者麦迪文、大法师埃提耶什和圣地卡拉赞连成一套。",
    "aya-coin-rogue":
        "艾雅，玉莲帮主提供伪造的硬币。用低费法术铺垫大回合，附带额外资源和一次突然的生命削减。",
    "sneaky-herald-rogue":
        "把压力藏在潜行后面，铺开兆示的收益，再用迦罗娜或死亡之翼收尾。",
    "mug-shaman":
        "靠施法来转化你的核心牌。穆格·兹伊提供以法术为核心的英雄技能，小朋友补充元素弹药。",
    "zee-herald-shaman":
        "把兹伊的双倍战吼和兆示卡牌结合，再放出升级过的死亡之翼。",
    "herald-warlock":
        "做大手牌并强化死亡之翼。高弗雷保住超抽的牌，而「毁灭」把储备的恶魔拉进战场。",
    "egg-warlock":
        "打碎凯洛斯的蛋，直到孵出 20/20 的嘲讽。用荆棘大德鲁伊复制有用的亡语，再用安布拉反复触发。",
    "dragon-warrior":
        "按曲线打出巨龙和炮手。火炬清掉挡路的随从，突牙则把自我伤害变成一个大威胁。",
    "cannon-pirate-warrior":
        "先铺炮手，再用海盗配合提高它们的炮击，最后让手持火炮把它们再打一遍。",
    "casino-mage":
        "从时光循环者托奇、「泰坦降临」和机灵的即兴舞者手里一张张掏法术，再让米尔牢斯·法力风暴把每个法术都变成随从。",
    "discover-quest-mage":
        "发现 8 张卡牌来完成「禁忌序列」，再让源石把你没选的那些选项全部打出。",
    "rafaam-warlock":
        "40 张牌里塞了十张拉法姆。靠清场和嘲讽活下来，把过去九张拉法姆都打出去，最后时空大盗拉法姆直接摧毁对方英雄。",
    "unholy-death-knight":
        "用难缠的亡灵铺满场面。靠交换积累尸体，再用墓地之力把小随从变成斩杀。",
    "stegodon-herenn-death-knight":
        "让「寒骨剑龙」的亡语反复造成伤害。高阶教徒赫雷恩开启链条，末日使者安布拉追加更多触发。",
    "blood-control-death-knight":
        "交换、治疗、清场，直到你的巨龙能接管局面。大型法力回合把防守开局变成反复的后期压制。",
    "raza-demon-hunter":
        "把抽牌变成恶魔和反复的英雄技能射击。法力返还让链条转起来，你只需要把传送门一个个走完。",
    "spell-demon-hunter":
        "一套无随从的卡组，把法术化成压制和被减费的恶魔。完成传送门，迎来强化过的布洛克斯加收尾。",
    "perennial-aggro-demon-hunter":
        "用休眠随从和巨龙给大威胁减费。一路压着打，等一轮繁忙的交换之后再把手牌补满。",
    "chef-druid":
        "撑过五个回合，再用主厨奈瑟雷克跳到十点法力。抽上「艾萨拉的胜利」洗进来的那些超规格随从。",
    "azshara-druid":
        "跳费拍出棘嗣幼龙，再用辛艾萨莉复制它。把对小随从的攻击转化成对敌方英雄的伤害。",
    "imbue-druid":
        "打自然法术让英雄技能的树人长大。不断重建场面，再把活下来的随从变成大攻击手。",
    "companion-hunter":
        "把之后的动物伙伴升级成更大的野兽。塔雅·陆行让后续召唤变成一波接一波的铺场。",
    "food-chain-quest-hunter":
        "打出四种不同攻击力的野兽来完成「食物链」。用奖励铺出下一波被减费的场面。",
    "magmaw-dinomancy-hunter":
        "抽到并给熔喉减费，再强化它那一堆附肢。「顶级恐龙学」把源源不断的野兽变成大型打手。",
    "magma-hound-hunter":
        "把英雄技能的增益集中在熔岩猎犬身上，再复制它。一次安全的突袭攻击就能把它的巨额攻击力撒向敌方目标。",
    "deios-mother-hunter":
        "给乌鳞斥候减费并复制，迎来一波直伤回合。环形山的尼利和时空领主戴欧斯会把收益成倍放大。",
    "leyline-mage":
        "花上几个回合升级并给魔网减费。把这份铺垫变成反复的召唤、廉价的抽牌，或者溢出的伤害。",
    "imbue-mage":
        "灌注英雄技能，拿到更多小精灵和分裂伤害。用这些小随从交换，直到艾森娜能给出最后一击。",
    "maiev-aggro-paladin":
        "用低费随从铺满场面，再让典狱官玛维把它们养大。圣盾能让你的攻击手活到收尾。",
    "mill-paladin":
        "靠奖品商贩强行让对手多抽牌，同时治疗和清场。把敌方牌库抽干，再让抽牌变成疲劳伤害。",
    "captured-archmage-paladin":
        "不断招募「被俘大法师」的复制体，直到它们的亡语被唤醒。用末日使者安布拉重复伤害来收尾。",
    "quest-murloc-paladin":
        "召唤鱼人海来完成「潜入葛拉卡」。永久增益让每一波都比上一波更大。",
    "dude-paladin":
        "永久强化你的白银之手新兵，然后再多召唤一些。救赎者阿拉托尔能把一支已就绪的场面翻倍成斩杀威胁。",
    "imbue-paladin":
        "灌注英雄技能并洗入巨龙传送门。有选择的抽牌会把传送门变成一浪接一浪的场面。",
    "azalina-thief-priest":
        "带着从敌方牌库里抄来的复制体，以四十点生命开局。用对手的牌配合解场，后期再用圣者麦迪文铺出场面。",
    "khelos-egg-priest":
        "敲开凯洛斯的蛋并复制它的各个阶段，孵出大型嘲讽。复生和反复的亡语让孵化在被解掉之后仍能继续。",
    "prepare-soothsayer-priest":
        "尽早准备预言师，然后复制并重建一堵嘲讽墙。反复的亡语会带来治疗和新的六费随从。",
    "ruby-sanctum-priest":
        "强化你的治疗，再用红玉圣殿把治疗转成伤害。「欢迎回家！」重新打开地点，再爆一波。",
    "wilted-shadow-otk-priest":
        "在手牌里强化「枯萎之影」，把它的生命转成攻击。给敌方英雄治疗，反而会逼出对它的一轮又一轮攻击。",
    "alexstrasza-otk-priest":
        "给翻倍后的「阿莱克丝塔萨，生命守护者」那一回合减费。把自己治满，让成对的战吼变成收尾伤害。",
    "two-bit-rogue":
        "每张牌都精确花两点法力，用来养「玉莲帮捣蛋鬼」的伤害。被减费的八费随从给这套牌第二个收益点。",
    "stealth-burn-rogue":
        "用潜行保护低费攻击手，再给它们的攻击加码。法术伤害和时空飞刃在第一次冲击之后继续提供射程。",
    "ysera-fatigue-rogue":
        "让伪装的特工复制体死掉，再反复触发它们强迫的抽牌。把敌方牌库抽空，最后一条链就变成疲劳。",
    "lie-in-wait-quest-rogue":
        "洗牌完成「暗中设伏」，然后建立反复的忍者压制。潜行攻击帮忙抽牌并给下一波减费。",
    "slice-and-dice-otk-rogue":
        "给一手爆发法术减费，再用「随缘刀法」重放这个回合。法术伤害让每一把反复的飞刀都更致命。",
    "imbue-rogue":
        "灌注，得到源源不断的、来自其它职业的减费随从。重放有用的战吼，一直重建到攻击能收尾为止。",
    "elise-rogue":
        "用领航员伊莉斯造出专属地点，再重放她拿到更多。灵活的资源加上后期的大威胁，能把对手的答案磨光。",
    "dark-gift-rogue":
        "留住一个黑暗之赐随从来强化「燃薪之剑」。武器挥砍和高效的连击回合让场面持续输出。",
    "herald-shaman":
        "在嘲讽后面交换的同时积累兆示升级。不断成长的风怒武器，或强化过的「灭世者死亡之翼」，都能收尾。",
    "masochist-shaman":
        "把自然伤害转成「时流亡魂」的增益。借助场面领先，打出反复的武器攻击和兆示威胁。",
    "quest-shaman":
        "打出六种不同的随从类型来完成「群山之灵」。用奖励和一次可能的冲锋攻击，把场面换成伤害。",
    "elemental-aggro-shaman":
        "用低费元素养大「哀嚎蒸汽」，再烧穿挡路的随从。强化过的火焰法术和反复的亡语负责收尾。",
    "agamaggan-warlock":
        "把阿迦玛甘分裂成更便宜的复制体，再把这些牌冲到敌方英雄的生命上。谨慎的手牌减费让爆发能继续。",
    "drake-warlock":
        "用蝙蝠面具把「土石幼龙」复制到整个场面。减费加上时空领主戴欧斯，把你的回合结束变成一波伤害。",
    "dragon-shreds-warlock":
        "先埋下时间碎片，再把它们花在带吸血的巨型突袭龙上。高效的场面和增益让你的攻击一浪接一浪。",
    "khelos-egg-warrior":
        "在叠甲和抽牌的同时敲开凯洛斯的蛋。末日使者安布拉的额外复制会反复孵出更多巨型嘲讽。",
    "logosh-warrior":
        "收集血斗士洛戈什，靠交换串起一串更大的召唤。每个亡语都直接从你手里拉出下一个威胁。",
    "spell-damage-burn-warrior":
        "伤害「时光扭曲先知」来强化你的直伤法术。用低费牌循环，再把护甲和解牌变成一波爆发收尾。",
    "gladiator-recruit-warrior":
        "用「角斗开战」招募大型随从。复制并复活伟岸的德拉克雷斯，清掉敌方场面并持续进攻。",
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    data = json.load(open(TARGET, encoding="utf-8"))
    changed = missing = 0
    seen = set()
    for row in data["recipes"]:
        zh = PREVIEW.get(row["id"])
        if not zh:
            continue
        seen.add(row["id"])
        if row.get("preview") != zh:
            changed += 1
            if args.dry_run:
                print("  %-34s %r -> %r" % (row["id"], (row.get("preview") or "")[:48], zh[:48]))
        row["preview"] = zh

    missing = sorted(set(PREVIEW) - seen)
    print("翻译 %d 条 preview（其中改动 %d 条）" % (len(seen), changed))
    if missing:
        print("配方里找不到这些 id:", missing)

    # 检查还有没有英文 preview
    left = [r["id"] for r in data["recipes"]
            if r.get("preview") and not any("\u4e00" <= c <= "\u9fff" for c in r["preview"])]
    if left:
        print("仍是英文的 preview:", left)

    if not args.dry_run and changed:
        json.dump(data, open(TARGET, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print("已写入", TARGET)


if __name__ == "__main__":
    main()
