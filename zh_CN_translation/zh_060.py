# -*- coding: utf-8 -*-
"""SoloStone 0.6.0 新增文本的简体中文译文。

风格：炉石官方简体中文译名、卡名用「」、卡组名用社区通俗简称。
只收录 SoloStone 0.6.0 新增或改写的文本。
"""

# ---------------------------------------------------------------- 商店新增商品
CATALOG_DESC_ZH = {
    "pack-classic": "五张经典卡牌；保证至少一张稀有或更高品质。",

    "recipe-classic-control-warrior": "用「铸甲师」和「盾牌格挡」堆叠护甲，用「盾牌猛击」和「斩杀」清掉威胁，最后靠「格罗玛什·地狱咆哮」「阿莱克丝塔萨」和「拉格纳罗斯」终结对局。",
    "recipe-classic-midrange-shaman": "用低费解牌、「野性狼魂」和「火元素」控住场面，再用「石化武器」配合「毁灭之锤」或「奥拉基尔」打出爆发斩杀。",
    "recipe-classic-miracle-rogue": "在「隐藏」保护下用「加基森拍卖师」刷低费法术过穿牌库，再用「火车王里诺艾」「暗影步」和「冷血」打出爆发。",
    "recipe-classic-control-paladin": "用「生而平等」配合「狂野炎术师」或「奉献」清场，把生命值抬出斩杀线，再靠「提里奥·弗丁」和「拉格纳罗斯」耗死对手。",
    "recipe-classic-midrange-hunter": "用「饥饿的秃鹫」和「放狗」补充手牌，用「驯兽师」强化野兽，六费拍下「长鬃草原狮」接管场面。",
    "recipe-classic-combo-druid": "用「激活」和「野性成长」跳费抢节奏，靠「冰风雪人」和「利爪德鲁伊」争夺场面，最后用「自然之力」加「野蛮咆哮」完成斩杀。",
    "recipe-classic-zoo-warlock": "用高效的低费随从铺满场面，靠「恐狼前锋」和「阿古斯防御者」赚到交换优势，再用「末日守卫」和「灵魂之火」快速终结。",
    "recipe-classic-freeze-mage": "用「冰霜新星」「末日预言者」和「寒冰屏障」拖住对手场面并过到直伤，再拍下「阿莱克丝塔萨」，用「火球术」「寒冰箭」和「冰枪术」收尾。",
    "recipe-classic-control-priest": "用「治疗之环」配合「受伤的剑圣」或「奥金尼灵魂祭司」，靠「秘教暗影祭司」和「思维窃取」赚取价值，拖到后期取胜。",
    "recipe-classic-handlock": "靠「生命分流」养大手牌，四费拍下「暮光幼龙」和「山岭巨人」，用「日怒保卫者」和「阿古斯防御者」架起嘲讽，低血量时用「熔核巨人」反打。",
    "recipe-classic-ramp-druid": "用「野性成长」「激活」和「滋养」提前拍出高身材嘲讽，让对手被「利爪德鲁伊」「战争古树」和「塞纳里奥」组成的高墙压垮。",
    "recipe-classic-trap-hunter": "前期用「麻风侏儒」「爆炸陷阱」和「冰冻陷阱」压低对手血量，顺便给「鹰角弓」补充耐久，最后用「冲锋」和「杀戮命令」收尾。",
}

# deck-* 商品描述格式固定：「配方 + 缺少的经典卡牌：<配方名>」

# ---------------------------------------------------------------- 新增配方
# id -> (name, archetype, preview)；preview 与 catalog 中同名商品的 Description 一致
RECIPE_ZH = {
    "classic-control-warrior":   ("控制战士",   "经典控制战",   CATALOG_DESC_ZH["recipe-classic-control-warrior"]),
    "classic-midrange-shaman":   ("中速萨满",   "经典中速萨",   CATALOG_DESC_ZH["recipe-classic-midrange-shaman"]),
    "classic-miracle-rogue":     ("奇迹潜行者", "经典奇迹贼",   CATALOG_DESC_ZH["recipe-classic-miracle-rogue"]),
    "classic-control-paladin":   ("控制圣骑士", "经典控制骑",   CATALOG_DESC_ZH["recipe-classic-control-paladin"]),
    "classic-midrange-hunter":   ("中速猎人",   "经典中速猎",   CATALOG_DESC_ZH["recipe-classic-midrange-hunter"]),
    "classic-combo-druid":       ("咆哮德鲁伊", "经典咆哮德",   CATALOG_DESC_ZH["recipe-classic-combo-druid"]),
    "classic-zoo-warlock":       ("动物园术士", "经典动物园术", CATALOG_DESC_ZH["recipe-classic-zoo-warlock"]),
    "classic-freeze-mage":       ("冰霜法师",   "经典冰法",     CATALOG_DESC_ZH["recipe-classic-freeze-mage"]),
    "classic-control-priest":    ("控制牧师",   "经典控制牧",   CATALOG_DESC_ZH["recipe-classic-control-priest"]),
    "classic-handlock":          ("手牌术士",   "经典手牌术",   CATALOG_DESC_ZH["recipe-classic-handlock"]),
    "classic-ramp-druid":        ("跳费德鲁伊", "经典跳费德",   CATALOG_DESC_ZH["recipe-classic-ramp-druid"]),
    "classic-trap-hunter":       ("陷阱猎人",   "经典陷阱猎",   CATALOG_DESC_ZH["recipe-classic-trap-hunter"]),
}

# ---------------------------------------------------------------- 经典 NPC 卡组名
CLASSIC_DECK_NAME_ZH = {
    "npc-classic-axe-infantry":           "战斧步兵",
    "npc-classic-weapon-rush":            "武器快攻战",
    "npc-classic-armor-control":          "护甲控制战",
    "npc-classic-enrage-patrol":          "激怒巡队战",
    "npc-classic-totem-patrol":           "图腾巡队萨",
    "npc-classic-stormcaller":            "唤雷萨",
    "npc-classic-doomhammer-midrange":    "毁灭之锤中速萨",
    "npc-classic-windfury-workshop":      "风怒工坊萨",
    "npc-classic-defias-crew":            "迪菲亚团伙贼",
    "npc-classic-weapon-tempo":           "武器节奏贼",
    "npc-classic-miracle-rogue":          "奇迹贼",
    "npc-classic-violet-teachers":        "紫罗兰教师贼",
    "npc-classic-recruit-captain":        "新兵队长骑",
    "npc-classic-divine-rush":            "神圣快攻骑",
    "npc-classic-tirion-control":         "弗丁控制骑",
    "npc-classic-blessed-shields":        "祝福之盾骑",
    "npc-classic-beast-tracker":          "野兽追踪猎",
    "npc-classic-eaglehorn-traps":        "鹰角弓陷阱猎",
    "npc-classic-savannah-midrange":      "草原狮中速猎",
    "npc-classic-hound-pack":             "猎犬群猎",
    "npc-classic-grove-guardians":        "林地守卫德",
    "npc-classic-ancient-ramp":           "古树跳费德",
    "npc-classic-savage-combo":           "野蛮咆哮德",
    "npc-classic-token-grove":            "铺场林地德",
    "npc-classic-flame-imp-zoo":          "烈焰小鬼动物园",
    "npc-classic-doomguard-zoo":          "末日守卫动物园",
    "npc-classic-molten-handlock":        "熔核手牌术",
    "npc-classic-demon-bargain":          "恶魔交易术",
    "npc-classic-apprentice-burn":        "学徒直伤法",
    "npc-classic-secret-tempo":           "奥秘节奏法",
    "npc-classic-alexstrasza-freeze":     "红龙冰法",
    "npc-classic-frost-elementals":       "冰霜元素法",
    "npc-classic-cleric-patrol":          "牧师巡队",
    "npc-classic-divine-spirit":          "神圣之灵牧",
    "npc-classic-auchenai-control":       "奥金尼控制牧",
    "npc-classic-shadow-council":         "暗影议会牧",
}

# ---------------------------------------------------------------- 0.6 新增 UI 文本
# 不含日志/调试/异常消息，不含代码标识符与正则片段。
UI_ZH = {
    # 牌局追踪器 / 统计
    "Deck Tracker": "牌局追踪器",
    "Deck Stats": "卡组统计",
    "Tracker Options": "追踪器选项",
    "Opponent Tracker": "对手追踪器",
    "Secret Helper": "奥秘助手",
    "Mulligan Guide": "起手换牌指南",
    "Hand Chips": "手牌标记",
    "Counter Chips": "计数标记",
    "Card Art": "卡牌原画",
    "Card History": "卡牌历史",
    "Attack Counter": "攻击次数计数",
    "Enable All": "全部开启",
    "Disable All": "全部关闭",
    "Countdown\n(with Turn Timer)": "回合倒计时\n（需开启回合计时）",
    "Show Opponents' Pets": "显示对手的宠物",
    "Touch Controls": "触控操作",
    "UI Mode: ": "界面模式：",
    "UI Mode settings unavailable": "界面模式设置不可用",
    "Touch Controls settings unavailable": "触控操作设置不可用",

    "Against each class": "对阵各职业",
    "Games played": "已进行对局",
    "Recent games": "最近对局",
    "Mulligan win rate ": "起手保留胜率 ",
    "Win rates over ": "胜率基于 ",
    "Win rates start with your next game": "胜率从下一场对局开始统计",
    "card win rates start with your next game": "各卡胜率从下一场对局开始统计",
    "No games yet": "暂无对局",
    "No finished games yet. Play a match and your decks show up here.": "还没有已完成的对局。打一场比赛后，你的卡组就会出现在这里。",
    "No opponents recorded yet.": "尚未记录任何对手。",
    "No cards seen yet": "尚未看到任何卡牌",
    "None yet.": "暂无。",
    "Got in the mulligan.": "起手换牌时获得。",
    "In their opening hand, kept in the mulligan.": "在其起手牌中，换牌时保留。",
    "Kept: never offered": "保留：从未提供",
    "Battlecries played this game": "本局打出的战吼数",
    "Spells cast this game": "本局施放的法术数",
    "Secret: not from their class": "奥秘：非本职业",
    "Unknown card": "未知卡牌",
    "Temporary: it leaves their hand at the end of the turn.": "临时牌：回合结束时离开其手牌。",
    "The Coin, for going second.": "后手获得的幸运币。",
    "at the start of the game": "对局开始时",
    "battlecry minions": "战吼随从",
    "Came to hand ": "进入手牌 ",
    "Returned to hand ": "回到手牌 ",
    "Hero Power Imbued ": "英雄技能已灌注 ",
    " card in hand": " 张手牌",
    " cards in hand": " 张手牌",
    " in deck": " 张在牌库",
    " that died": " 已死亡",
    " left unseen": " 未见",
    " hides them)": " 会隐藏它们）",
    " with card stats": " 的卡牌数据",
    " (mods apply to cards ": " （增益作用于卡牌 ",

    # 追踪器选项说明
    "In a match, list the cards still in your deck, from what you have seen leave it and go into it. Off by default. Also in Options > Tracker Options.":
        "对局中列出仍在你牌库里的卡牌，依据你已看到的离场与入库记录推算。默认关闭。也可在「选项 > 追踪器选项」中设置。",
    "In a match, list the opponent's cards you have seen: played, summoned, revealed or discarded from their deck, and the ones they created. Off by default. Also in Options > Tracker Options.":
        "对局中列出你已看到的对手卡牌：打出的、召唤的、揭示的、从牌库中弃掉的，以及他们生成的。默认关闭。也可在「选项 > 追踪器选项」中设置。",
    "In a match, while the opponent has a hidden Secret, list the Secrets their class could have beside their hero and dim the ones your plays have ruled out. Hover a name for its text. Off by default. Also in Options > Tracker Options.":
        "对局中当对手有未触发的奥秘时，在其英雄旁列出该职业可能携带的奥秘，并把已被你的操作排除的变暗。悬停名称可查看卡牌说明。默认关闭。也可在「选项 > 追踪器选项」中设置。",
    "In a match, put a chip on a hero power with how many times it was Imbued, and beside a quest or other counter with its progress. Off by default. Also in Options > Tracker Options.":
        "对局中在英雄技能上放一个标记，显示它被灌注的次数；在任务或其他计数器旁显示进度。默认关闭。也可在「选项 > 追踪器选项」中设置。",
    "In a match, put a chip under each card in the opponent's hand: a letter for how it came (T drawn at the start of a turn, D drawn by a card, C created, R returned, K kept, M from the mulligan) and the round, red when it is Temporary. Hover a chip for more. Off by default. Also in Options > Tracker Options (Hand Chips).":
        "对局中在对手每张手牌下方放一个标记：字母表示来源（T 回合开始抽到、D 被卡牌抽到、C 生成、R 回手、K 换牌保留、M 起手换牌），并标出回合数；临时牌显示为红色。悬停标记可查看详情。默认关闭。也可在「选项 > 追踪器选项」（手牌标记）中设置。",
    "In a match, show beside each hero how much it can still attack for this turn, or could on its next turn. Off by default. Also in Options > Tracker Options.":
        "对局中在每个英雄旁显示本回合还能造成多少攻击伤害，或下回合可能的攻击力。默认关闭。也可在「选项 > 追踪器选项」中设置。",
    "In a match, hovering a card that resurrects minions, recasts spells or repeats Battlecries shows the cards it would draw on, at 40% size. Off by default. Also in Options > Tracker Options.":
        "对局中悬停一张能复活随从、重复施放法术或再次触发战吼的卡牌时，以 40% 大小显示它会影响的卡牌。默认关闭。也可在「选项 > 追踪器选项」中设置。",
    "During the mulligan, show under each card how often you kept it and your win rate with it in your opening hand. Off by default. Also in Options > Tracker Options.":
        "起手换牌时，在每张卡牌下方显示你保留它的频率，以及它出现在起手牌中时的胜率。默认关闭。也可在「选项 > 追踪器选项」中设置。",
    "In a match with the Turn Timer option on, show the time left in each turn above the End Turn button. Off by default. Also in Options > Tracker Options (Countdown).":
        "开启回合计时选项后，在「结束回合」按钮上方显示本回合剩余时间。默认关闭。也可在「选项 > 追踪器选项」（回合倒计时）中设置。",
    "Show each card's art in the deck tracker's rows. Off by default. Also in Options > Tracker Options.":
        "在牌局追踪器的每一行显示该卡牌的原画。默认关闭。也可在「选项 > 追踪器选项」中设置。",
    "Show the deck's record under the deck tracker's title, and let the stats key add each card's win rates. Off by default. Also in Options > Tracker Options.":
        "在牌局追踪器标题下显示该卡组的战绩，并让统计按键追加每张卡的胜率。默认关闭。也可在「选项 > 追踪器选项」中设置。",
    "The key that hides and shows the deck tracker, attack counters and turn countdown during a match.":
        "对局中显示或隐藏牌局追踪器、攻击次数计数和回合倒计时的按键。",
    "The key that shows and hides the card win rates in the deck tracker during a match.":
        "对局中显示或隐藏牌局追踪器内各卡胜率的按键。",
    "Use touch controls instead of mouse controls. Applies immediately.":
        "使用触控操作代替鼠标操作。立即生效。",
    "Choose Desktop, Tablet, or Phone layout for the next start.":
        "选择下次启动时使用的界面布局：桌面、平板或手机。",

    # 经典模式
    "Classic Decks": "经典卡组",
    "Classic Druid": "经典德鲁伊",
    "Classic Legend": "经典传说",
    "Classic starter": "经典入门",
    "Legacy Pack": "经典卡包",
    "Build a deck with Classic cards.": "用经典卡牌组建一套卡组。",
    "Choose a deck for the selected ranked format.": "为所选的排位模式选择一套卡组。",
    "Classic cards require a Classic deck.": "经典卡牌需要经典卡组。",
    "Classic decks do not have sideboards.": "经典卡组没有备牌。",
    "Classic recipes do not have sideboards.": "经典配方没有备牌。",
    "Classic matches require two Classic decks.": "经典对局需要两套经典卡组。",
    "Classic opponents are unavailable.": "经典对手当前不可用。",
    "Classic recipe requires a new matching Classic deck.": "经典配方需要新建一套与之匹配的经典卡组。",
    "Classic world requires a Classic library.": "经典世界需要经典卡牌库。",
    "Classic is unavailable on this client": "此客户端不支持经典模式",
    "Classic is unavailable on this client.": "此客户端不支持经典模式。",
    "Classic play is not available on this client.": "此客户端无法进行经典模式对局。",
    "The Classic deck is incomplete or contains unowned cards.": "该经典卡组不完整，或含有未拥有的卡牌。",
    "The client has no Classic format or collection set.": "客户端没有经典模式或经典卡牌收藏数据。",
    "The deck tray has no compatible format configuration.": "卡组栏没有兼容的模式配置。",
    "The loaded format picker has no usable Classic controls.": "已加载的模式选择器没有可用的经典模式控件。",
    "The selected deck and pending match formats differ.": "所选卡组与待开始对局的模式不一致。",
    "Match mode must agree with the deck format.": "对局模式必须与卡组格式一致。",
    "This client is missing part of Classic. Standard is available and your Classic collection, decks and rank are saved.":
        "此客户端缺少部分经典模式内容。标准模式仍可使用，你的经典收藏、卡组和排名都会保留。",
    "Not a Standard Deck": "不是标准卡组",
    "Invalid format.": "无效的模式。",
    "Recipe only — cards not included; build this Classic deck in Collection": "仅配方——不含卡牌；请在收藏中组建这套经典卡组",
    "Recipe only — cards not included; build this Classic deck in Collection.": "仅配方——不含卡牌；请在收藏中组建这套经典卡组。",
    "Recipe plus missing Classic cards and a saved, ready-to-play Classic deck.": "配方 + 缺少的经典卡牌，并保存为可直接使用的经典卡组。",
    "Recipe plus missing Classic cards; saved as a ready-to-play Classic deck": "配方 + 缺少的经典卡牌；保存为可直接使用的经典卡组",

    # 提示与错误弹窗（面向玩家，非日志）
    "File check failed: client.config, which another tool has changed since setup. Deck trackers such as Hearthstone Deck Tracker, Firestone or NetEase Toolbox rewrite this file when they run. Restore client.config and exclude the SoloStone folder in the tracker so it stops rewriting the file, or uninstall SoloStone from Windows Settings keeping your saves and run setup again, then start SoloStone. Only the supported, unchanged client and SoloStone payload can be used.":
        "文件校验失败：client.config 在安装后被其他工具修改过。Hearthstone Deck Tracker、Firestone、网易盒子等牌局追踪器运行时会重写此文件。请恢复 client.config，并在追踪器中排除 SoloStone 文件夹以免再次改写；或者在 Windows 设置中卸载 SoloStone（保留存档）后重新运行安装程序，再启动 SoloStone。只能使用受支持的、未经改动的客户端与 SoloStone 载荷。",
    "SoloStone could not read this computer's network interfaces. On Linux, start the game only from the SoloStone launcher, which runs it without network access.":
        "SoloStone 无法读取本机的网络接口。在 Linux 上，请只通过 SoloStone 启动器启动游戏，它会在无网络访问的环境下运行游戏。",
    "SoloStone found network access (": "SoloStone 检测到网络连接（",
    "Mass disenchant preview is incomplete. Reopen the collection and try again.": "批量分解预览不完整。请重新打开收藏后再试。",
    "Mass disenchant preview is out of date. Reopen the collection and try again.": "批量分解预览已过期。请重新打开收藏后再试。",
    "Card preview IDs exhausted.": "卡牌预览编号已用尽。",
    "Finish the current match first.": "请先完成当前对局。",
    "Help": "帮助",
}
