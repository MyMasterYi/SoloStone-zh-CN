# -*- coding: utf-8 -*-
"""第四轮补译：按第四版实机截图补齐的界面文案。

覆盖：商店卡组详情面板、对局结算 / 详细战绩、段位名与晋级横幅、借用套牌、
创建存档向导标题、配方标签。

条目格式：(类型, 方法, 下标, 原文, 译文)
  - 下标是该方法内**非空 ldstr 的顺序号**，与 dump / patch_spec 完全一致
  - 原文用于校验，不匹配会报错而不是静默跳过
  - 已确认是**比较键**的位置一律不列（见每节的注释）
"""

ROUND4 = [
    # ---------------------------------------------------------------- 商店：卡组详情面板
    # Header：#0 "Recipe" 是与 LocalShopProduct.Kind 的比较键，保持英文；只改 #1/#2 的显示文本
    ("NativeShopDecks", "Header", 1, "Ready-made deck", "现成卡组"),
    ("NativeShopDecks", "Header", 2, "Recipe", "配方"),

    # 卡组 / 配方 两种变体标签
    ("NativeShop", "DeckVariants", 1, "Ready-made", "现成卡组"),
    ("NativeShop", "DeckVariants", 2, "Recipe", "配方"),
    ("NativeShop", "DeckFirstVariant", 1, "Ready-made", "现成卡组"),
    ("NativeShop", "DeckFirstVariant", 2, "Recipe", "配方"),

    # 商店卡片的说明行（#0/#1/#4/#7 是比较键，未列）
    ("NativeShopDecks", "Records", 5,
     "Recipe plus missing cards, Core included; saved as a ready-to-play deck",
     "配方 + 缺少的卡牌（含核心卡），并保存为可直接使用的卡组"),
    ("NativeShopDecks", "Records", 6,
     "Recipe only — cards not included; build it in the deck builder",
     "仅配方——不含卡牌；请在卡组编辑器中组建"),
    ("NativeShopDecks", "Records", 8,
     "Recipe plus missing Classic cards; saved as a ready-to-play Classic deck",
     "配方 + 缺少的经典卡牌；保存为可直接使用的经典卡组"),
    ("NativeShopDecks", "Records", 9,
     "Recipe only — cards not included; build this Classic deck in Collection",
     "仅配方——不含卡牌；请在收藏中组建这套经典卡组"),

    # 详情正文（拼接片段，顺序敏感；#3 "Recipe" 是比较键，未列）
    ("NativeShopDecks", "Details", 4, "Recipe only — cards not included. You own ",
     "仅配方——不含卡牌。你已拥有 "),
    ("NativeShopDecks", "Details", 5, " of ", " / "),
    ("NativeShopDecks", "Details", 6, " cards.", " 张卡牌。"),
    ("NativeShopDecks", "Details", 7, "You own all ", "你已拥有全部 "),
    ("NativeShopDecks", "Details", 8, " cards.", " 张卡牌。"),
    ("NativeShopDecks", "Details", 9, " Nothing missing — ", " 没有缺少——"),
    ("NativeShopDecks", "Details", 10, " gold.", " 金币。"),
    ("NativeShopDecks", "Details", 11, "Core ", "核心 "),
    ("NativeShopDecks", "Details", 12, "locked Core ", "未解锁核心 "),
    ("NativeShopDecks", "Details", 13, "You own ", "你已拥有 "),
    ("NativeShopDecks", "Details", 14, " of ", " / "),
    ("NativeShopDecks", "Details", 15, " cards. Missing: ", " 张卡牌。缺少："),
    ("NativeShopDecks", "Details", 16, " (", "（"),
    ("NativeShopDecks", "Details", 17, ", ", "、"),
    ("NativeShopDecks", "Details", 18, ") — ", "）——"),
    ("NativeShopDecks", "Details", 19, " gold.", " 金币。"),
    ("NativeShopDecks", "Details", 20, "; ", "；"),
    ("NativeShopDecks", "Details", 21, "\nMissing cards: ", "\n缺少的卡牌："),
    ("NativeShopDecks", "Details", 22, "; +", "；另 +"),
    ("NativeShopDecks", "Details", 23, " more", " 张"),
    ("NativeShopDecks", "Details", 24, "; +", "；另 +"),
    ("NativeShopDecks", "Details", 25, " more", " 张"),

    # 卡组套件抵扣行
    ("NativeShopDecks", "KitLine", 0, " Deck kit applied (up to ", " 已应用卡组套件（最高抵扣 "),
    ("NativeShopDecks", "KitLine", 1, " gold). Full price: ", " 金币）。原价："),
    ("NativeShopDecks", "KitLine", 2, " gold.", " 金币。"),
    ("NativeShopDecks", "KitLine", 3, " Deck kit applied. Full price: ", " 已应用卡组套件。原价："),
    ("NativeShopDecks", "KitLine", 4, ".", "。"),

    # 稀有度名（枚举 -> 显示名，纯展示）
    ("NativeShopDecks", "RarityName", 0, "Other", "其他"),
    ("NativeShopDecks", "RarityName", 1, "Legendary", "传说"),
    ("NativeShopDecks", "RarityName", 2, "Epic", "史诗"),
    ("NativeShopDecks", "RarityName", 3, "Rare", "稀有"),
    ("NativeShopDecks", "RarityName", 4, "Common", "普通"),
    ("NativeShopDecks", "RarityName", 5, "Free", "免费"),

    # 配方标签（#0 "meta" 是比较键；难度 / 风格由 Capital 转换，已在 zhcap 里另做映射）
    ("RecipeLibrary", "Label", 1, "Fan favourite", "人气推荐"),
    ("RecipeLibrary", "Label", 2, "Meta", "环境"),
    ("RecipeLibrary", "Label", 3, ", ", "，"),
    ("RecipeLibrary", "Label", 4, ", ", "，"),

    # 难度名（#0-#2 是小写输入键，未列）
    ("NpcDifficultyIds", "Name", 3, "Easy", "简单"),
    ("NpcDifficultyIds", "Name", 4, "Medium", "中等"),
    ("NpcDifficultyIds", "Name", 5, "Hard", "困难"),
    ("NpcDifficultyIds", "Name", 6, "Extreme", "极难"),

    # ---------------------------------------------------------------- 对局结算：段位行
    # #10 "Lost" 是比较键，未列
    ("LocalResultsReceipt", "get_RankText", 0, "Casual · no rank change", "休闲 · 段位不变"),
    ("LocalResultsReceipt", "get_RankText", 1, "Arena run: ", "竞技场战绩："),
    ("LocalResultsReceipt", "get_RankText", 2, " wins, ", " 胜，"),
    ("LocalResultsReceipt", "get_RankText", 3, " losses", " 负"),
    ("LocalResultsReceipt", "get_RankText", 4, "Rank: ", "段位："),
    ("LocalResultsReceipt", "get_RankText", 6, " (", "（"),
    ("LocalResultsReceipt", "get_RankText", 8, " stars)", " 星）"),
    ("LocalResultsReceipt", "get_RankText", 9, " star)", " 星）"),
    ("LocalResultsReceipt", "get_RankText", 11, " (no stars lost)", "（不扣星）"),
    ("LocalResultsReceipt", "get_RankText", 12, " · bonus stars x", " · 连胜奖励 ×"),
    ("LocalResultsReceipt", "get_RankText", 13, " · win streak", " · 连胜中"),

    # 职业进度行
    ("LocalResultsReceipt", "get_ProgressionText", 0, " class progress +", " 职业进度 +"),
    ("LocalResultsReceipt", "get_ProgressionText", 1, " XP", " 经验"),
    ("LocalResultsReceipt", "get_ProgressionText", 2, "\nLevel up: ", "\n升级："),
    ("LocalResultsReceipt", "get_ProgressionText", 3, " to ", " → "),
    ("LocalResultsReceipt", "get_ProgressionText", 4, "\nCore unlocked: ", "\n解锁核心卡："),
    ("LocalResultsReceipt", "get_ProgressionText", 5, ", ", "、"),
    ("LocalResultsReceipt", "get_ProgressionText", 6, "\nClass rewards: ", "\n职业奖励："),
    ("LocalResultsReceipt", "get_ProgressionText", 7, ", ", "、"),
    ("LocalResultsReceipt", "get_ProgressionText", 8, "\nCard Mastery: ", "\n卡牌精通："),
    ("LocalResultsReceipt", "get_ProgressionText", 9, ", ", "、"),
    ("LocalResultsReceipt", "get_ProgressionText", 10, "\nNext: ", "\n下一目标："),
    ("LocalResultsReceipt", "get_ProgressionText", 12, "\nPortraits unlocked: ", "\n解锁头像："),
    ("LocalResultsReceipt", "get_ProgressionText", 13, ", ", "、"),

    # 同一条进度摘要的另一份实现
    ("LocalProfile", "ProgressionSummary", 0,
     "\n\nClass XP +0 (historical class unavailable)", "\n\n职业经验 +0（历史职业不可用）"),
    ("LocalProfile", "ProgressionSummary", 2, " XP +", " 经验 +"),
    ("LocalProfile", "ProgressionSummary", 3, "\nLevel up: ", "\n升级："),
    ("LocalProfile", "ProgressionSummary", 4, " to ", " → "),
    ("LocalProfile", "ProgressionSummary", 5, "\nCore unlocked: ", "\n解锁核心卡："),
    ("LocalProfile", "ProgressionSummary", 6, ", ", "、"),
    ("LocalProfile", "ProgressionSummary", 7, "\nClass rewards: ", "\n职业奖励："),
    ("LocalProfile", "ProgressionSummary", 8, ", ", "、"),
    ("LocalProfile", "ProgressionSummary", 9, "\nPortraits unlocked: ", "\n解锁头像："),
    ("LocalProfile", "ProgressionSummary", 10, ", ", "、"),

    # ---------------------------------------------------------------- 对局奖励摘要
    # #0 STANDARD / #7 Lost / #8 Abandoned / #9 Won / #20 Lost / #21 Tied / #23 Tied 是比较键
    ("LocalRewardPresentation", "CurrentSummary", 1, "STANDARD", "标准"),
    ("LocalRewardPresentation", "CurrentSummary", 2, " gold", " 金币"),
    ("LocalRewardPresentation", "CurrentSummary", 3, " dust", " 奥术之尘"),
    ("LocalRewardPresentation", "CurrentSummary", 4, "1 ", "1 "),
    ("LocalRewardPresentation", "CurrentSummary", 6, "pack", "个卡包"),
    ("LocalRewardPresentation", "CurrentSummary", 10,
     "No match rewards earned.", "未获得对局奖励。"),
    ("LocalRewardPresentation", "CurrentSummary", 11,
     "No match rewards: only victories roll a reward.", "无对局奖励：只有胜利才会结算奖励。"),
    ("LocalRewardPresentation", "CurrentSummary", 12,
     "No match rewards: the encounter ended before four turns.", "无对局奖励：对局在四回合前结束。"),
    ("LocalRewardPresentation", "CurrentSummary", 13,
     "No rewards: the encounter was interrupted.", "无奖励：对局被中断。"),
    ("LocalRewardPresentation", "CurrentSummary", 14,
     "No rewards: the encounter was conceded.", "无奖励：对局已认输。"),
    ("LocalRewardPresentation", "CurrentSummary", 15, "Achievement reward", "成就奖励"),
    ("LocalRewardPresentation", "CurrentSummary", 16, "s", ""),
    ("LocalRewardPresentation", "CurrentSummary", 17,
     " saved. Open Details. No ordinary victory reward.",
     " 已保存。打开「详细战绩」查看。没有普通胜利奖励。"),
    ("LocalRewardPresentation", "CurrentSummary", 18, "Match reward: ", "对局奖励："),
    ("LocalRewardPresentation", "CurrentSummary", 19, ", ", "、"),
    ("LocalRewardPresentation", "CurrentSummary", 24, "Loss", "败北"),
    ("LocalRewardPresentation", "CurrentSummary", 25, "Draw", "平局"),
    ("LocalRewardPresentation", "CurrentSummary", 26,
     " reward: 1/3 of a victory roll (then pace scaled).",
     " 奖励：按胜利结算的 1/3（再按节奏缩放）。"),
    ("LocalRewardPresentation", "CurrentSummary", 30,
     " achievement rewards saved.\nOpen Feats from the home screen to inspect every condition and exact reward.",
     " 项成就奖励已保存。\n在主页打开「功绩」可查看每个条件与准确奖励。"),

    # 晋级横幅文案
    ("LocalRewardPresentation", "TierRewardText", 0, "your opponent", "你的对手"),
    ("LocalRewardPresentation", "TierRewardText", 1, "You beat ", "你击败了 "),
    ("LocalRewardPresentation", "TierRewardText", 2, " to reach ", "，晋升到 "),
    ("LocalRewardPresentation", "TierRewardText", 3, " reached", " 已达成"),
    ("LocalRewardPresentation", "TierRewardText", 4, " pack(s)", " 个卡包"),
    ("LocalRewardPresentation", "TierRewardText", 5, "Recipe: ", "配方："),
    ("LocalRewardPresentation", "TierRewardText", 6, ": ", "："),
    ("LocalRewardPresentation", "TierRewardText", 7, " x", " ×"),
    ("LocalRewardPresentation", "TierRewardText", 8, "New challengers: ", "新挑战者："),
    ("LocalRewardPresentation", "TierRewardText", 9, ", ", "、"),

    # 里程碑奖励（#2 legend:1 / #7 floor:diamond-5 / #28 trophy:legend-1 / #31 Legacy 是比较键）
    ("LocalTierRewardPlan", "Build", 3, "You beat ", "你击败了 "),
    ("LocalTierRewardPlan", "Build", 4, "You dethroned ", "你取代了 "),
    ("LocalTierRewardPlan", "Build", 5, " to reach ", "，抵达 "),
    ("LocalTierRewardPlan", "Build", 6, " reached", " 已达成"),
    ("LocalTierRewardPlan", "Build", 8, "\nFrom here, nobody goes easy on you.",
     "\n从这里开始，没人会对你手下留情。"),
    ("LocalTierRewardPlan", "Build", 9, "\nFrom here, nobody goes easy on you.",
     "\n从这里开始，没人会对你手下留情。"),
    ("LocalTierRewardPlan", "Build", 10, "From here, nobody goes easy on you.",
     "从这里开始，没人会对你手下留情。"),
    ("LocalTierRewardPlan", "Build", 13, " Gold", " 金币"),
    ("LocalTierRewardPlan", "Build", 14, "COMMON", "普通"),
    ("LocalTierRewardPlan", "Build", 15, "RARE", "稀有"),
    ("LocalTierRewardPlan", "Build", 16, "EPIC", "史诗"),
    ("LocalTierRewardPlan", "Build", 17, "LEGENDARY", "传说"),
    ("LocalTierRewardPlan", "Build", 20, "Craft any ", "可制作任意 "),
    ("LocalTierRewardPlan", "Build", 21, " (x", "（×"),
    ("LocalTierRewardPlan", "Build", 22, ")", "）"),
    ("LocalTierRewardPlan", "Build", 25, "New card back: ", "新卡背："),
    ("LocalTierRewardPlan", "Build", 26, "Deck kit: claim a ready-made deck in the Shop",
     "卡组套件：在商店领取一套现成卡组"),
    ("LocalTierRewardPlan", "Build", 27, "Trophy: ", "奖杯："),
    ("LocalTierRewardPlan", "Build", 29, "Legend", "传说"),
    ("LocalTierRewardPlan", "Build", 30, "Legend #1", "传说第 1 名"),
    ("LocalTierRewardPlan", "Build", 32, "Legend deck saved", "传说卡组已保存"),
    ("LocalTierRewardPlan", "Build", 33, "Legend deck: legacy claim", "传说卡组：旧版领取"),
    ("LocalTierRewardPlan", "Build", 34, "Recipe: ", "配方："),
    ("LocalTierRewardPlan", "Build", 37, "New challengers: ", "新挑战者："),
    ("LocalTierRewardPlan", "Build", 38, ", ", "、"),

    # ---------------------------------------------------------------- 段位名
    # 只用于拼显示名（"Bronze 10"）；成就校验用的是 QueuedNpcBand，另有一套英文字符串，不受影响
    ("LocalProfile", "RankName", 0, "Legend", "传说"),
    ("LocalProfile", "RankName", 1, "Bronze", "青铜"),
    ("LocalProfile", "RankName", 2, "Silver", "白银"),
    ("LocalProfile", "RankName", 3, "Gold", "黄金"),
    ("LocalProfile", "RankName", 4, "Platinum", "铂金"),
    ("LocalProfile", "RankName", 5, "Diamond", "钻石"),
    ("LadderRules", "RankName", 0, "Legend", "传说"),
    ("LadderRules", "RankName", 1, "Bronze", "青铜"),
    ("LadderRules", "RankName", 2, "Silver", "白银"),
    ("LadderRules", "RankName", 3, "Gold", "黄金"),
    ("LadderRules", "RankName", 4, "Platinum", "铂金"),
    ("LadderRules", "RankName", 5, "Diamond", "钻石"),

    # ---------------------------------------------------------------- 借用套牌
    ("NativeUIProbe", "ShowLoanerTooltip", 0, "Loaner Deck", "借用套牌"),
    ("NativeUIProbe", "ShowLoanerTooltip", 1,
     "Ready to play. Cards cannot be edited. Customize its look using your favorite hero skin, card back and pet in Collection.",
     "可直接使用，卡牌不可编辑。可在收藏中更换喜欢的英雄皮肤、卡背和宠物来定制外观。"),
    # ⚠️ "Loaner: " 前缀是生成/校验配对的内部键：ExpectedHeader 与
    # CraftingRecipe 负责生成原生套牌名，ValidateNative 用同一个前缀校验。
    # 曾把生成端译成「借用套牌：」而漏改校验端，导致 ValidateNative 抛
    # "Native selected contents differ from projection"，原生 UI 被 BLOCKED，
    # 主菜单加载不完、启动停在存档选择器（死循环）。三处必须保持一致，
    # 因此这里保持英文原文，不要翻译。


    # ---------------------------------------------------------------- 创建存档向导
    ("NativeProfileMenu", "BuildWizard", 9, "Name", "名称"),
    ("NativeProfileMenu", "BuildWizard", 16, "Meta", "环境版本"),
    ("NativeProfileMenu", "PaceRows", 1, "Pace", "游戏节奏"),
    ("NativeProfileMenu", "DifficultyRows", 1, "NPC Difficulty", "对手难度"),
]

# RecipeLibrary.Capital 把 recipes 里的 difficulty / style token 首字母大写后直接显示，
# 这里给一份「token -> 中文」映射，由 patch_tool 的 zhcap 子命令重写方法体。
CAPITAL_MAP = {
    "easy": "简单",
    "medium": "中等",
    "hard": "困难",
    "extreme": "极难",
    "aggro": "快攻",
    "tempo": "节奏",
    "midrange": "中速",
    "control": "控制",
    "combo": "组合技",
    "fun": "娱乐",
    "strong": "强势",
}
