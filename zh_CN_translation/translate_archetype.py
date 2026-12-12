# -*- coding: utf-8 -*-
"""翻译 recipes-v1.json 的 archetype 字段（屏幕上显示的卡组名）

命名口径：炉石社区通俗叫法 + 职业简称（DK/瞎/德/猎/法/骑/牧/贼/萨/术/战）
"""
import json

# archetype 英文 -> 中文
ARCHETYPE_ZH = {
    "Agamaggan Warlock": "猪术",
    "Alexstrasza OTK Priest": "阿莱克丝塔萨OTK牧",
    "All-Minion Herald": "纯随从兆示萨",
    "Aya Coin Rogue": "艾雅贼",
    "Azalina Thief Priest": "剽窃牧",
    "Azshara Druid": "艾萨拉德",
    "Blood Control Death Knight": "鲜血控制DK",
    "Burn Mage": "直伤法",
    "Captured Archmage Paladin": "被俘大法师骑",
    "Casino Mage": "托奇法",
    "Chef Druid": "主厨德",
    "Companion Hunter": "伙伴猎",
    "Dark Gift Rogue": "暗影赐福贼",
    "Deathrattle Herald Demon Hunter": "亡语兆示瞎",
    "Deios M.O.T.H.E.R. Hunter": "灌注OTK猎",
    "Discover Quest Mage": "发现任务法",
    "Dragon Hunter": "龙猎",
    "Dragon Shreds Warlock": "龙鳞术",
    "Dragon Warrior": "龙战",
    "Drake Warlock": "龙裔术",
    "Dude Paladin": "报告骑",
    "Egg Death Knight": "蛋DK",
    "Egg Warlock": "蛋术",
    "Elemental Aggro Shaman": "元素快攻萨",
    "Elise Rogue": "伊莉丝贼",
    "Equilibrium Quest Priest": "任务牧",
    "Food Chain Quest Hunter": "食物链任务猎",
    "Gladiator Recruit Warrior": "角斗士新兵战",
    "Herald Death Knight": "兆示DK",
    "Herald Shaman": "兆示萨",
    "Herald Warlock": "兆示术",
    "Hero Attack / Ramp": "口德",
    "Imbue Control": "灌注控制牧",
    "Imbue Druid": "灌注德",
    "Imbue Mage": "灌注法",
    "Imbue Paladin": "灌注骑",
    "Imbue Rogue": "灌注贼",
    "Infinity Paladin": "无限骑",
    "Khelos Egg Priest": "蛋牧",
    "Khelos Egg Warrior": "蛋战",
    "Leyline Mage": "灵脉法",
    "Lie in Wait Quest Rogue": "守株待兔任务贼",
    "Lo'Gosh Warrior": "洛戈什战",
    "Magma Hound Hunter": "熔岩猎犬猎",
    "Magmaw Dinomancy Hunter": "熔喉驯兽猎",
    "Maiev Aggro Paladin": "玛维快攻骑",
    "Manastorm Mage": "法力风暴法",
    "Masochist Shaman": "自残萨",
    "Mill Paladin": "爆牌骑",
    "Mug Shaman": "抢掠萨",
    "Perennial Aggro Demon Hunter": "常青快攻瞎",
    "Pirate Cannoneers": "海盗炮战",
    "Prepare Soothsayer Priest": "预言家牧",
    "Pure Paladin": "纯骑",
    "Quest Murloc Paladin": "任务鱼人骑",
    "Quest Shaman": "任务萨",
    "Rafaam Warlock": "拉法姆术",
    "Ramp Dragons": "跳费龙德",
    "Raza Demon Hunter": "缚链者拉兹瞎",
    "Ruby Sanctum Priest": "红玉圣殿牧",
    "Slice and Dice OTK Rogue": "打2贼",
    "Sneaky Herald Rogue": "潜行兆示贼",
    "Spell Damage Burn Warrior": "法伤直伤战",
    "Spell Demon Hunter": "法术瞎",
    "Stealth Burn Rogue": "潜行直伤贼",
    "Stegodon Herenn Death Knight": "剑龙赫伦DK",
    "Tripwire Hunter": "绊线猎",
    "Two-Bit Rogue": "小喽啰贼",
    "Unholy Death Knight": "邪DK",
    "Void Demon Hunter": "虚空瞎",
    "Wilted Shadow OTK Priest": "枯萎暗影OTK牧",
    "Ysera Fatigue Rogue": "伊瑟拉疲劳贼",
}

p = 'data/shop/recipes-v1.json'
d = json.load(open(p, 'r', encoding='utf-8'))
translated = 0
missing = []
for x in d['recipes']:
    a = x.get('archetype', '')
    if a in ARCHETYPE_ZH:
        x['archetype'] = ARCHETYPE_ZH[a]
        translated += 1
    elif a:
        missing.append(a)

json.dump(d, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
print(f'翻译完成：{translated} 个 archetype')
if missing:
    print('未覆盖的 archetype：')
    for m in missing:
        print('  ', m)
else:
    print('全部 archetype 已覆盖，无遗漏')
