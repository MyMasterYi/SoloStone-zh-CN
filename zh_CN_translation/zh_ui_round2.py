# -*- coding: utf-8 -*-
"""0.6.0 第二轮 UI 补译：牌局追踪器、卡组统计、卡牌记录、商店说明、卡组选择器提示。

第一轮只覆盖了菜单级标签与新增商品；第二轮补齐 0.6 新功能里真正显示给玩家的细节文本。
每条都用「类型 + 方法 + 字符串下标 + 原文」定位，避免把逻辑比较键（如 DeckStatsText.Result 里的
第一个 "Won"、LocalProfile 里的 "Standard"、NativeShop 里的 "Classic"）一起改掉。
"""

# (类型, 方法, 下标, 英文原文, 中文译文)
ROUND2 = [
    # ---------------------------------------------------------- 卡组统计：文本拼装
    ("DeckStatsText", "Result", 1, "Lost", "负"),
    ("DeckStatsText", "Result", 2, "Won", "胜"),
    ("DeckStatsText", "Against", 0, "vs ", "对 "),
    ("DeckStatsText", "ClassName", 2, "Demon Hunter", "恶魔猎手"),
    ("DeckStatsText", "ClassName", 3, "Death Knight", "死亡骑士"),
    ("DeckRecordText", "Format", 0, " W - ", " 胜 - "),
    ("DeckRecordText", "Format", 1, " L", " 负"),

    # ---------------------------------------------------------- 卡组统计页
    ("NativeStatsScreen", "Draw", 2, "Close", "关闭"),
    ("NativeStatsScreen", "Detail", 0, "Ranked ", "排名 "),
    ("NativeStatsScreen", "Detail", 2, "     Casual ", "     休闲 "),
    ("NativeStatsScreen", "Detail", 11, "Cards", "卡牌"),
    ("NativeStatsScreen", "Detail", 12, "over ", "共 "),
    ("NativeStatsScreen", "Detail", 13, " games", " 局"),
    ("NativeStatsScreen", "Detail", 14, " game", " 局"),
    ("NativeStatsScreen", "Detail", 17, "Mulligan", "换牌"),
    ("NativeStatsScreen", "Detail", 18, "Kept", "保留"),
    ("NativeStatsScreen", "Detail", 19, "Drawn", "抽到"),
    ("NativeStatsScreen", "Detail", 20, "Played", "打出"),
    ("NativeStatsScreen", "Detail", 22, " of ", " / "),
    ("NativeStatsScreen", "Detail", 26, "vs ", "对 "),
    ("NativeStatsScreen", "Detail", 27, " (", "（"),
    ("NativeStatsScreen", "Detail", 30, " turns   ", " 回合   "),
    ("NativeStatsScreen", "Detail", 31, "Ranked", "排名"),
    ("NativeStatsScreen", "Detail", 32, "Casual", "休闲"),

    # ---------------------------------------------------------- 牌局追踪器
    ("NativeMatchTracker", ".cctor", 0, "Opponent", "对手"),
    ("NativeMatchTracker", ".cctor", 1, "Opponent", "对手"),
    ("NativeMatchTracker", ".cctor", 2, "Mulligan", "换牌"),
    ("NativeMatchTracker", ".cctor", 3, "Drawn", "抽到"),
    ("NativeMatchTracker", ".cctor", 4, "Played", "打出"),
    ("NativeMatchTracker", ".cctor", 5, "Deck", "卡组"),
    ("NativeMatchTracker", ".cctor", 6, "Deck", "卡组"),
    ("NativeMatchTracker", "Tick", 0, "Deck", "卡组"),
    ("NativeMatchTracker", "Tick", 1, "Opponent", "对手"),
    ("NativeMatchTracker", "Draw", 3, " cards", " 张牌"),
    ("NativeMatchTracker", "Draw", 4, " card", " 张牌"),
    ("NativeMatchTracker", "Draw", 7, " games", " 局"),
    ("NativeMatchTracker", "Draw", 8, " game", " 局"),
    ("NativeMatchTracker", "Draw", 9, " (", "（"),
    ("NativeMatchTracker", "DrawOpponent", 2, "Created", "生成"),
    ("NativeMatchTracker", "MulliganGuide", 0, "Kept ", "保留 "),
    ("NativeMatchTracker", "MulliganGuide", 1, " of ", " / "),
    ("NativeMatchTracker", "Counter", 0, "Attack ", "攻击 "),
    ("NativeMatchTracker", "Counter", 1, "Attack ", "攻击 "),

    # ---------------------------------------------------------- 卡牌记录小标签
    ("CardChips", "TagText", 0, "Temporary", "临时"),
    ("CardChips", "TagText", 1, "Returned", "已回手"),
    ("CardChips", "TagText", 2, "Drawn", "抽到"),
    ("CardChips", "TagText", 3, "Created", "生成"),
    ("CardChips", "Hand", 1, "on turn ", "第"),
    ("CardChips", "Hand", 3, " by ", " 回合，来自 "),
    ("CardChips", "Hand", 8, "Coin", "幸运币"),
    ("CardChips", "Hand", 11, "Drawn ", "抽到于"),
    ("CardChips", "Hand", 14, "Created ", "生成于"),
    ("CardChips", "Hand", 19, "It is ", "已知为 "),
    ("CardChips", "Hand", 12, ".", "。"),
    ("CardChips", "Hand", 15, ".", "。"),
    ("CardChips", "Hand", 18, ".", "。"),
    ("CardChips", "Hand", 20, ".", "。"),
    ("CardChips", "Hand", 22, ".", "。"),
    ("CardChips", "HeroPower", 0, "Imbue ", "灌注 "),
    ("CardChips", "HeroPower", 2, " times.", " 次。"),
    ("CardChips", "HeroPower", 3, " time.", " 次。"),
    ("CardChips", "Quest", 1, "Progress", "进度"),
    ("CardChips", "Quest", 3, " of ", " / "),

    # ---------------------------------------------------------- 奥秘助手
    ("NativeSecretHelper", "Draw", 0, " Secrets: ", " 个奥秘："),
    ("NativeSecretHelper", "Draw", 1, " possible", " 种可能"),
    ("NativeSecretHelper", "Draw", 2, "Secret: ", "奥秘："),
    ("NativeSecretHelper", "Draw", 3, " possible", " 种可能"),
    ("NativeSecretHelper", "Draw", 4, " Secrets: not from their class", " 个奥秘：并非其职业奥秘"),

    # ---------------------------------------------------------- 卡组选择器：不可用原因
    ("LocalProfile", "NotPlayableReason", 0, "The saved deck no longer exists.", "该存档卡组已不存在。"),
    ("LocalProfile", "NotPlayableReason", 5, "The saved deck is a ", "该存档卡组是"),
    ("LocalProfile", "NotPlayableReason", 6, " deck; only Standard decks can be played.",
     " 卡组；只能进行标准模式对局。"),
    ("LocalProfile", "NotPlayableReason", 7, "The saved deck holds Wild cards (", "该存档卡组含狂野卡牌（"),
    ("LocalProfile", "NotPlayableReason", 9, "); replace them to play Standard.",
     "）；请替换后才能进行标准对局。"),
    ("LocalProfile", "NotPlayableReason", 10,
     "The saved deck is incomplete. Acquire missing cards before playing.",
     "该存档卡组不完整，请先补齐缺少的卡牌再开始对局。"),

    # ---------------------------------------------------------- 开局提示
    ("NativeUIProbe", "StartPicked", 19, "Incomplete deck", "卡组不完整"),
    ("NativeUIProbe", "StartPicked", 20,
     "Acquire missing cards and complete this deck before playing.",
     "请先补齐缺少的卡牌并完成这套卡组，再开始对局。"),
    ("LocalLadder", "StartSelected", 4, "Rematch unavailable: rematch is Ranked-only",
     "无法重赛：仅排名模式支持重赛"),
    ("LocalLadder", "StartSelected", 5, "Arena has no rematch, Casual or saved-deck start.",
     "竞技场不支持重赛、休闲或已保存卡组的开局。"),
    ("LocalLadder", "StartSelected", 6, "Arena deck is not staged.", "竞技场卡组尚未就绪。"),
    ("LocalLadder", "StartSelected", 14, "Match could not start: ", "对局无法开始："),
    ("LocalRematch", "Encounter", 5, "rematch is Ranked-only (last match was Casual)",
     "仅排名模式支持重赛（上一场为休闲）"),
    ("LocalRematch", "Encounter", 6, "no rematch in Arena (last match was Arena)",
     "竞技场不支持重赛（上一场为竞技场）"),

    # ---------------------------------------------------------- 卡组代码导入
    ("NativeDeckCodeImport", "Plan", 1, "This deck code is for a class SoloStone does not have.",
     "该卡组代码对应的职业在 SoloStone 中不存在。"),
    ("NativeDeckCodeImport", "Plan", 2, "This deck code is damaged.", "该卡组代码已损坏。"),
    ("NativeDeckCodeImport", "Plan", 3, "This deck code holds no cards.", "该卡组代码不含任何卡牌。"),
    ("NativeDeckCodeImport", "Plan", 4, "None of the cards in this deck code can be used here.",
     "该卡组代码中的卡牌都无法在此使用。"),
    ("NativeDeckCodeImport", "Plan", 5, "This deck code holds more cards than a deck can: ",
     "该卡组代码的卡牌数量超过卡组上限："),
    ("NativeDeckCodeImport", "Plan", 6, " of ", " / "),

    # ---------------------------------------------------------- 商店商品说明
    ("NativeShop", "Description", 6,
     " Includes its starting form. Finish matches of at least four turns without conceding for 100 pet XP. "
     "Forms unlock at 750, 2,750 and 6,750 total XP. Buying equips it for your next match.",
     " 含初始形态。完整打完至少四回合且未认输的对局可获得 100 点宠物经验。"
     "形态在累计 750、2750、6750 点经验时解锁。购买后会在下一场对局中装备。"),
    ("NativeShop", "Description", 7, "No pet in your matches. Click to unequip.",
     "对局中不带宠物。点击卸下。"),
    ("NativeShop", "Description", 8, "Game board: ", "对战面板："),
    ("NativeShop", "Description", 9, " Click to equip; used from your next match.",
     " 点击装备；从下一场对局开始使用。"),
    ("NativeShop", "Description", 10, "Random owned game board, picked for each match.",
     "在已拥有的对战面板中随机，每场对局重新抽取。"),
    ("NativeShop", "Description", 12, "Main menu theme: ", "主菜单主题："),
    ("NativeShop", "Description", 13, " Click to equip; shown from the next start of SoloStone.",
     " 点击装备；从下次启动 SoloStone 起显示。"),
    ("NativeShop", "Description", 14, "Random owned main menu theme, rolled at each start of SoloStone.",
     "在已拥有的主菜单主题中随机，每次启动 SoloStone 时重新抽取。"),
    ("NativeShop", "Description", 16,
     "Recipe plus missing cards (Core cards not yet unlocked included) and a saved, ready-to-play deck.",
     "配方 + 缺少的卡牌（含尚未解锁的核心卡牌），并保存为可直接使用的卡组。"),
    ("NativeShop", "Description", 19, "Recipe only — cards not included; build it in the deck builder.",
     "仅配方——不含卡牌；请在卡组编辑器中组建。"),
    ("NativeShop", "Description", 21, "One local ", "本地上架的 "),
    ("NativeShop", "Description", 22, " pack.", " 卡包。"),
    ("NativeShop", "Description", 24, " gold.", " 金币。"),

    # ---------------------------------------------------------- 经典模式不可用
    ("NativeFormatLock", "ReportClassicUnavailable", 1, "CLASSIC UNAVAILABLE", "经典模式不可用"),

    # ---------------------------------------------------------- 商店分类 / 分区标题
    ("NativeShop", "BuildSections", 2, "Cards", "卡牌"),
    ("NativeShop", "BuildSections", 6, "Packs", "卡包"),
    ("NativeShop", "BuildSections", 8, "Local packs", "本地卡包"),
    ("NativeShop", "BuildSections", 10, "Decks I", "卡组 I"),
    ("NativeShop", "BuildSections", 12, "Decks II", "卡组 II"),
    ("NativeShop", "BuildSections", 14, "Meta", "主流"),
    ("NativeShop", "BuildSections", 16, "Fan favourite", "人气推荐"),
    ("NativeShop", "BuildSections", 21, "Classic", "经典"),
    ("NativeShop", "BuildSections", 26, "Meta", "主流"),
    ("NativeShop", "BuildSections", 28, "Fan favourite", "人气推荐"),
    ("NativeShop", "BuildSections", 31, "Cosmetics", "装饰品"),
    ("NativeShop", "BuildSections", 34, "Hero Skins", "英雄皮肤"),
    ("NativeShop", "BuildSections", 39, "Card Backs", "卡背"),
    ("NativeShop", "BuildSections", 42, "Card Backs", "卡背"),
    ("NativeShop", "BuildSections", 46, "Coins", "幸运币"),
    ("NativeShop", "BuildSections", 49, "Coins", "幸运币"),
    ("NativeShop", "BuildSections", 53, "Pets", "宠物"),
    ("NativeShop", "BuildSections", 55, "No pet", "不带宠物"),
    ("NativeShop", "BuildSections", 58, "Pets — 5,000 gold each", "宠物——每只 5,000 金币"),
    ("NativeShop", "BuildSections", 61, "Boards", "对战面板"),
    ("NativeShop", "BuildSections", 63, "Random and classic boards", "随机与经典对战面板"),
    ("NativeShop", "BuildSections", 66, "Expansion boards", "扩展包对战面板"),
    ("NativeShop", "BuildSections", 69, "Game Themes", "游戏主题"),
    ("NativeShop", "BuildSections", 71, "Random and Classic", "随机与经典"),
    ("NativeShop", "BuildSections", 74, "Themes", "主题"),

    # ---------------------------------------------------------- 选项面板入口
    ("NativeOptionsPanels", "AddButtons", 2, "SoloStone Options", "SoloStone 选项"),

    # ---------------------------------------------------------- 存档菜单按钮
    ("NativeProfileMenu", "BuildSlots", 9, "Previous", "上一页"),
    ("NativeProfileMenu", "BuildSlots", 19, "Manage", "管理"),
    ("NativeProfileMenu", "BuildSlots", 21, "Done", "完成"),
    ("NativeProfileMenu", "BuildSlots", 26, "Cancel", "取消"),
    ("NativeProfileMenu", "BuildWizard", 3, "Create", "创建"),
    ("NativeProfileMenu", "BuildWizard", 7, "Cancel", "取消"),
    ("NativeProfileMenu", "BuildWizard", 17, "Violet Hold — September 2026", "紫罗兰监狱 — 2026 年 9 月"),
    ("NativeProfileMenu", "BuildWizard", 19, "Violet Hold — September 2026", "紫罗兰监狱 — 2026 年 9 月"),
]

# LocalDecks 静态构造里的起始卡组：卡组名 / 对手名 / 玩法说明（同名串在本方法内全部替换）
STARTER_DECKS = {
    "Mage: spell tempo": "法师：法术节奏",
    "Ember, the Spellweaver": "织法者·余烬",
    "Develop minions; freeze threats; finish with burn.": "铺开随从；冻结对方威胁；用直伤法术收尾。",

    "Warrior: weapons and value": "战士：武器与价值",
    "Bram, the Ironkeeper": "铁壁者·布拉姆",
    "Trade with weapons; build armor; win the board.": "用武器交换；积累护甲；赢下场面。",

    "Priest: healing control": "牧师：治疗控制",
    "Mira, the Patient": "耐心者·米拉",
    "Heal your board; answer big threats; outlast opponents.": "治疗己方随从；化解大威胁；比对手更持久。",

    "Mage: frost and burst": "法师：冰霜与爆发",
    "Neris, the Winter Sage": "冬贤·内里斯",
    "Freeze dangerous boards; use Doomsayer; prepare Alexstrasza and spell burst.":
        "冻结危险的场面；用「末日预言者」清场；准备好「阿莱克丝塔萨」与法术爆发。",

    "Warrior: armor control": "战士：护甲控制",
    "Garron, the Last Bastion": "最后壁垒·加隆",
    "Armor and efficient removal; finish with heavy threats or Grommash.":
        "叠护甲并高效解场；用重型威胁或「格罗玛什」终结。",

    "Priest: Inner Fire combo": "牧师：「心灵之火」连击",
    "Selene, the Spiritbinder": "缚灵者·塞勒涅",
    "Keep a healthy minion alive; combine Divine Spirit with Inner Fire for a decisive attack.":
        "保住一个高血量随从；用「神圣之灵」配合「心灵之火」打出决定性一击。",

    "Paladin: Recruit value": "圣骑士：新兵价值",
    "Aldric, the Just": "公正者·奥德里克",
    "Build Recruits; strengthen the board; trade efficiently.": "铺开新兵；强化场面；高效交换。",

    "Paladin: board control": "圣骑士：场面控制",
    "Seraph, the Arbiter": "仲裁者·塞拉芙",
    "Control attack and health; build Recruits; win with durable threats.":
        "控制攻击力与生命值；铺开新兵；用耐久的威胁取胜。",
}

# 经典起始卡组的标题前缀与说明（LocalDecks/<>c 的 .cctor 回调）
CLASSIC_STARTER = {
    "Classic ": "经典",
    "Classic starter": "经典起始卡组",
}
