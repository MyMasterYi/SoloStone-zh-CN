# -*- coding: utf-8 -*-
"""SoloStone 汉化资源包生成脚本
不改任何代码，只翻译数据文件(JSON)里的作者原创可见文本 + 用官方中文译名替换暴雪内容名。
输出与源文件同结构的汉化版 JSON，供替换使用。
"""
import json
import os

from dict_zh import SET_ZH, HERO_SKIN_ZH, CARD_BACK_ZH, COIN_ZH
from deck_desc_zh import DECK_DESC_ZH, DECK_NAME_ZH

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # SoloStone/
DATA = os.path.join(ROOT, "data")
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")

PACK_RULE_EN = "Five Normal cards; Rare or better guaranteed. Legendary within first 10, then within 40 packs; Epic within 10. Retail fair rules pending generator integration."
PACK_RULE_ZH = "五张普通卡牌；保证稀有或更高品质。前 10 包内必出传说，之后 40 包内必出传说；10 包内必出史诗。零售公平规则待生成器接入。"


def load_json(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def save_json(obj, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=1)
        f.write("\n")


def zh(en, *tables):
    for t in tables:
        if en in t:
            return t[en]
    return en


def main():
    rel = lambda *p: os.path.join(OUT, *p)

    # ------------------------------------------------------------------
    # A) catalog-v1.json —— 商店目录
    # ------------------------------------------------------------------
    catalog = load_json(os.path.join(DATA, "shop", "catalog-v1.json"))
    n_name = n_desc = 0
    for p in catalog["Products"]:
        d = p.get("Description", "")
        if not d:
            continue
        kind = p.get("Kind")
        if kind == "Pack":
            if d == PACK_RULE_EN:
                p["Description"] = PACK_RULE_ZH
                n_desc += 1
        elif kind == "HeroSkin":
            p["Description"] = zh(d, HERO_SKIN_ZH, SET_ZH)
            n_name += 1
        elif kind == "CardBack":
            p["Description"] = zh(d, CARD_BACK_ZH, SET_ZH)
            n_name += 1
        elif kind == "Coin":
            p["Description"] = zh(d, COIN_ZH)
            n_name += 1
        elif kind in ("HubTheme", "Board", "Pet"):
            p["Description"] = zh(d, SET_ZH, HERO_SKIN_ZH)
            n_name += 1
        elif kind in ("Recipe", "Deck"):
            # 玩法描述长句，或 "Recipe plus missing cards: XXX"
            if d in DECK_DESC_ZH:
                p["Description"] = DECK_DESC_ZH[d]
                n_desc += 1
            elif d.startswith("Recipe plus missing cards: "):
                name = d[len("Recipe plus missing cards: "):]
                p["Description"] = "配方 + 缺少的卡牌：" + zh(name, DECK_NAME_ZH)
                n_name += 1
    save_json(catalog, rel("shop", "catalog-v1.json"))
    print(f"[catalog] 名称类 {n_name} 条 + 描述类 {n_desc} 条")

    # ------------------------------------------------------------------
    # B) personalities-v1.json —— 性格标签与描述
    # ------------------------------------------------------------------
    label_zh = {
        "Confident pro": "自信高手",
        "Patient veteran": "耐心老手",
        "Cocky gambler": "自大赌徒",
        "Salty grinder": "易怒肝帝",
        "Showboat": "爱秀选手",
        "Silent tryhard": "沉默硬核",
        "Friendly newbie": "友好新手",
        "Thoughtful brewer": "沉思构筑者",
        "Speedrunner": "极速玩家",
        "Chaotic meme lord": "混沌梗王",
    }
    blurb_zh = {
        "Quick and decisive. Greets, respects a big turn, concedes cleanly when the board proves it is dead.":
            "出手果断。会打招呼，尊重对手的大回合，局势无望时干脆认输。",
        "Slow, kind and unhurried. Thanks you for everything and plays every game to the end.":
            "慢条斯理，友善从容。事事道谢，每局都打到最后。",
        "Fast, greedy, loud. Threatens early, crows over big turns and will poke fun at a clear misplay.":
            "快、贪、吵。开局就威胁，大回合时耀武扬威，还会当面讥讽明显的失误。",
        "Never concedes, rarely says well played, never cheats. Fires a Threaten back if you start it.":
            "从不认输，很少说打得好，也从不作弊。你若先威胁，他必回敬威胁。",
        "Every big turn is a highlight reel. Threatens on lethal and may mock one clear misplay; respects a comeback.":
            "每个大回合都像集锦。斩杀时出言威胁，偶尔讥讽一次明显失误；但也敬重翻盘。",
        "Netdecks, plays fast and says nothing. One Well Played when beaten, then gone.":
            "抄主流卡组，出手飞快，一言不发。落败时道一句打得好，然后离开。",
        "Still reading the cards. Says hello, gasps at your big turns, cheers its own, thanks you for the game.":
            "还在读卡牌说明。会打招呼，为你的大回合惊叹，为自己鼓劲，结束时道谢。",
        "Thinks long, experiments often and applauds a clever line, even against itself.":
            "思考良久，勤于尝试，为妙手鼓掌——哪怕妙手是打自己的。",
        "Plays like the rope is always lit. A quick hello, a quick gg, straight into the next queue.":
            "玩起来就像烧绳一直亮着。一句快速问候，一句快速 gg，然后直奔下一场。",
        "Here for the bit. Random Wows, ironic Oops, echoes your emotes and plays the meme to the last card.":
            "只为整活而来。随机惊叹，反讽失误，学你发表情，梗玩到最后一刻。",
    }
    pers = load_json(os.path.join(DATA, "npc", "personalities-v1.json"))
    lc = bc = 0
    for a in pers.get("archetypes", []):
        if a.get("label") in label_zh:
            a["label"] = label_zh[a["label"]]
            lc += 1
        if a.get("blurb") in blurb_zh:
            a["blurb"] = blurb_zh[a["blurb"]]
            bc += 1
    save_json(pers, rel("npc", "personalities-v1.json"))
    print(f"[personalities] 标签 {lc} 个 + 描述 {bc} 条")

    # ------------------------------------------------------------------
    # C) notables-v1.json —— NPC 人物简介
    # ------------------------------------------------------------------
    bio_zh = {
        "Top-500 regular who has played Dragon Warrior every season since the dragons came back.":
            "天梯前 500 的常客，自巨龙回归后每个赛季都在玩龙战士。",
        "Retired teacher. Plays slowly, says thanks, and never forgives a missed lethal (his own).":
            "退休教师。出牌很慢，常说谢谢，也从不原谅自己错过的斩杀。",
        "Plays fast, talks big and lives for the five-minion turn. Will tell you about it.":
            "出手快、口气大，为五随从的大回合而生，还会跟你炫耀。",
        "The name at the top of the board most nights. Counts your outs before you do, then greets you anyway.":
            "多数夜晚都挂在榜单顶端的名字。比你先算清你的解牌，然后照样跟你打招呼。",
        "Has never typed a word. Has also never missed a lethal anyone can remember.":
            "从没敲过一个字，也从没在任何人记忆中错失过一次斩杀。",
        "Plays like the rope owes him money. Ends turns before you finish reading them, and is usually right.":
            "玩起来像烧绳欠他钱。你还没读完回合他就结束了，而且通常没错。",
        "Took Thal'ena Corpse DK to the top fifty while everyone called it a meme. Applauds clever lines, even yours.":
            "在所有人都说它是梗的时候，把萨莱娜尸骸死亡骑士打进了前五十。会为妙手鼓掌，哪怕是你的。",
        "Every win was skill, every loss was the coin. Annoyingly good at Rogue either way.":
            "每场胜利都是技术，每场失利都怪硬币。不管怎样，盗贼都玩得让人恼火地好。",
        "Plays every game to the last card. Never concedes, rarely says well played, never takes a shortcut.":
            "每局都打到最后一刻。从不认输，很少说打得好，也从不走捷径。",
        "Druid since the first beta, Hunter on weekends. Thanks you for every game and wins most of them.":
            "从第一个测试版就在玩德鲁伊，周末玩猎人。每局都道谢，还赢下大多数。",
        "Treats every big turn like a highlight reel and emotes like one. Respects a comeback, grudgingly.":
            "把每个大回合都当集锦，表情也像在拍集锦。会心不甘情不愿地敬重翻盘。",
        "Hit Legend with a deck named after her cat. Emotes like a slot machine, plays like a calculator.":
            "用一副以自家猫命名的卡组打上传奇。表情像老虎机，出牌像计算器。",
        "Old tournament hand who still bows after every match. Knows the Paladin mirror better than the Paladins do.":
            "老资格的赛事选手，赛后仍会鞠躬。对圣骑士内战的理解比圣骑士自己还深。",
        "Night queue specialist. One emote per match, at the very end, if you earned it.":
            "深夜排位专家。每局只发一个表情，在最后，前提是你配得上。",
        "Writes long deck guides nobody asked for. They are usually correct, which is worse.":
            "写没人要的长篇卡组攻略，而且通常是对的，这更气人。",
        "Counts damage in his head faster than the animations play. Says gg and is already in the next queue.":
            "心算伤害比动画还快。一句 gg，人已在下一场。",
        "Queues at three in the morning, every morning, until the number goes up. Will not be rushed.":
            "每天凌晨三点排队，直到分数上涨。谁也催不动他。",
        "Believes every deck is one lucky draw from tier one. Sometimes proves it, loudly.":
            "相信每副卡组离 T1 只差一次神抽，有时还真大声证明了。",
        "Plays one pace and one way: slowly, kindly, and well.":
            "只有一种节奏一种打法：慢、温和，而且好。",
        "Nicest player in Legend. Says hello, gasps at your best turns, thanks you on the way out.":
            "传说里最友善的玩家。会打招呼，为你的精彩回合惊叹，离场时道谢。",
        "Plays face, talks face. If you misplay, you will hear about it once.":
            "打脸也话里有脸。你若失误，必会听到一句。",
        "Two kids, one hour a night and a new homebrew every Sunday. Half of them are great.":
            "两个娃，每晚一小时，每周日一副新自创卡组。其中一半很强。",
        "The name is aspirational. Plays every game out and fires back if you Threaten first.":
            "名字是理想。每局都打完，你若先威胁，他必回击。",
        "Every loss is a lesson he resents learning. Fair to the bone, salty to the core.":
            "每场失利都是他不情愿学的教训。为人极公正，骨子里却很咸。",
        "Insists the misplays are part of the plan. Occasionally they are.":
            "坚称失误是计划的一部分。偶尔还真是。",
        "Cold, quick and wordless. Concedes the moment the board says so.":
            "冷酷、迅捷、沉默。局势一说明白就立刻认输。",
        "Plays the odds, quotes the odds, ignores the odds. Threatens on lethal, every time.":
            "算概率、报概率、无视概率。每次斩杀都要威胁。",
        "Librarian by day. Greets everyone, means it, and quietly out-values you.":
            "白天是图书管理员。真心问候每个人，然后默默在价值上碾压你。",
        "Plays on lunch breaks. Every turn takes eight seconds or less.":
            "趁午休打两把。每回合不超过八秒。",
        "Talks like a pirate, plays like a pirate and emotes like the whole crew.":
            "说话像海盗，出牌像海盗，表情像一船海盗。",
        "Accountant. Tracks every card you have played and is very polite about it.":
            "会计。记下你出的每张牌，还非常客气。",
        "Retired gardener who treats every board like a hedge: patiently, and with shears.":
            "退休园丁，把每个场面都当树篱：耐心修剪。",
        "Laughs at his own bad luck and at your big turns. Mostly at the bad luck.":
            "嘲笑自己的坏运气，也笑你的大回合。主要是笑坏运气。",
        "Paladin or nothing. Fights for every point of health and never hands you the win.":
            "非圣骑士不玩。为每一点生命而战，绝不把胜利拱手相让。",
        "Gym coach energy. Cheers your good plays, cheers her own louder.":
            "健身教练的气场。为你的好牌喝彩，为自己的喝彩更大声。",
        "Will cast the funny spell over the right spell. Will also emote about it.":
            "宁可打搞笑的法术，也不打正确的法术，还会为此发表情。",
        "Builds walls, outlasts everyone and grumbles the whole way.":
            "筑墙，耗死所有人，全程嘟嘟囔囔。",
        "Morning person. Opens with Greetings, closes with Thanks and means both.":
            "早起的人。以问候开场，以道谢收尾，而且都出自真心。",
        "Diagnoses your deck from one turn. Prescribes card draw.":
            "一回合就能诊断你的卡组，处方是：抽牌。",
        "Copies the top deck, plays it straight and says nothing. Respectable.":
            "照抄天梯第一卡组，老老实实打，一言不发。可敬。",
        "Gold league's loudest Demon Hunter. Threatens on turn one, celebrates on turn five.":
            "黄金联赛最吵的恶魔猎手。第一回合威胁，第五回合庆祝。",
        "Learned the game to beat her kids at it. Now they ask her for deck advice.":
            "为赢自家孩子才学的游戏，如今反过来找她请教卡组。",
        "Lives for the last-card miracle and tells you when it lands.":
            "为最后一刻的神迹而生，中了还会告诉你。",
        "Picked Druid because of the trees. Stayed for the trees.":
            "因为树才选的德鲁伊，也因为树留了下来。",
        "Complains about every topdeck, including his own. Never quits a game early.":
            "抱怨每一次神抽，包括自己的。但从不提前退游戏。",
        "Burn, burn, end turn. Thinks the rope is a suggestion for other people.":
            "烧、烧、结束回合。觉得烧绳只是对别人的建议。",
        "Copied the top deck from a website yesterday. Still reading what the cards do.":
            "昨天才从网站抄了套顶配卡组，现在还在读卡牌说明。",
        "Pure vibes. Has never once played around anything and is having the time of their life.":
            "纯凭感觉。从没防过任何东西，还玩得开心极了。",
        "Calls himself the king of Bronze. Technically, on a good night, correct.":
            "自称青铜之王。严格来说，某个运气好的夜晚，他没说错。",
        "Crafts whatever has the cutest art. Has strong opinions about dragons.":
            "哪张牌面最可爱就合哪张。对巨龙颇有成见。",
        "Picked up the game at seventy-one. Patient, polite and better every week.":
            "七十一岁才入坑。耐心、有礼，一周比一周强。",
        "Builds decks by colour. So far that colour is green, and it is going surprisingly well.":
            "按颜色组卡组。目前那个颜色是绿，而且出奇地顺。",
        "Clocks in, plays face, clocks out. Has never seen a late game and sees no reason to.":
            "打卡、打脸、下班。从没见过后期，也不觉得有必要见。",
        "Bakes, apparently. Nobody has asked what goes in them, and nobody plans to.":
            "似乎会烘焙。没人问过里面放了什么，也没人打算问。",
        "Plays on the bus. Two stops a game, three if you stall, and she will notice if you stall.":
            "在公交上打牌。一局两站地，你若拖延就三站，而且她一定会注意到。",
        "Names every skeleton and announces them on arrival. Takes the deaths personally.":
            "给每具骷髅取名，上场时还逐一介绍。把它们的死记在心里。",
        "Naps between turns. Somehow still remembers every card you have played.":
            "回合之间打盹。奇怪的是仍记得你出过的每一张牌。",
        "Says it after every match. Has been saying it for eleven years. Means it every time.":
            "每局结束后都这么说，一说就是十一年，每次都发自真心。",
        "Brews a pot before each match and wishes you could have some. Heals everything, slowly.":
            "每局前泡一壶茶，希望你能来一杯。慢慢把一切都奶起来。",
        "Works nights at a cemetery. Says it is mostly paperwork. Plays like it is mostly paperwork.":
            "在墓地值夜班。说是大部分都是文书工作，出牌也像在走流程。",
    }
    notables = load_json(os.path.join(DATA, "npc", "notables-v1.json"))
    cnt = 0
    for n in notables.get("notables", []):
        if n.get("bio") in bio_zh:
            n["bio"] = bio_zh[n["bio"]]
            cnt += 1
    save_json(notables, rel("npc", "notables-v1.json"))
    print(f"[notables] 简介 {cnt} 条（共 {len(notables.get('notables', []))} 个 NPC）")

    # ------------------------------------------------------------------
    # D) decks-v1.json / recipes-v1.json —— 卡组名/配方名
    # ------------------------------------------------------------------
    decks = load_json(os.path.join(DATA, "npc", "decks-v1.json"))
    dc = 0
    for d in decks.get("decks", []):
        if d.get("name") in DECK_NAME_ZH:
            d["name"] = DECK_NAME_ZH[d["name"]]
            dc += 1
    save_json(decks, rel("npc", "decks-v1.json"))
    print(f"[decks] 卡组名 {dc} 条（共 {len(decks.get('decks', []))}）")

    recipes = load_json(os.path.join(DATA, "shop", "recipes-v1.json"))
    rc = 0
    items = recipes if isinstance(recipes, list) else recipes.get("recipes", [])
    for r in items:
        if isinstance(r, dict) and r.get("name") in DECK_NAME_ZH:
            r["name"] = DECK_NAME_ZH[r["name"]]
            rc += 1
    save_json(recipes, rel("shop", "recipes-v1.json"))
    print(f"[recipes] 配方名 {rc} 条")

    print("\n全部完成。输出目录:", OUT)


if __name__ == "__main__":
    main()
