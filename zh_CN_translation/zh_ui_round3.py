# -*- coding: utf-8 -*-
"""第三轮补译：按实机截图补齐残留英文，并把硬编码卡名表换成中文。

每条都是 (类型, 方法, ldstr 下标, 原文, 译文)：
原文用于校验，不符即报错 —— 绝不盲改。

刻意不改的（逻辑键，改了会坏）：
  LocalLadder.DrawResult[0] "Won" / [1] "Tied"
  LocalRewardPresentation.Summary 里的 "Won" / "Tied" / "Abandoned"
  DeckStats.Result 里的 "Won" 比较键
  LocalCardCatalog.ClassName 的职业名（被 HeroClass 解析用）
"""

# ---------------------------------------------------------------- 结算与奖励
ROUND3 = [
    # 自绘结果面板（无原生资产时的回退界面）
    ("LocalLadder", "DrawResult", 2, "DEFEAT", "战败"),
    ("LocalLadder", "DrawResult", 3, "DRAW", "平局"),
    ("LocalLadder", "DrawResult", 4, "VICTORY", "胜利"),
    ("LocalLadder", "DrawResult", 5, "SAVE PENDING", "保存中"),
    ("LocalLadder", "DrawResult", 6, "Replay saved pack", "查看已保存的卡包"),
    ("LocalLadder", "DrawResult", 7, "Menu", "菜单"),
    ("LocalLadder", "DrawResult", 8, "Continue to native picker", "继续选牌"),
    ("LocalLadder", "DrawResult", 9, "Menu", "菜单"),
    ("LocalLadder", "DrawResult", 10, "Retry save", "重试保存"),
    ("LocalLadder", "DrawPlaying", 2, "Concede", "认输"),

    # 结算摘要正文
    ("LocalRewardPresentation", "Summary", 0,
     "A settled reward record is required.", "需要已结算的奖励记录。"),
    ("LocalRewardPresentation", "Summary", 4, "DEFEAT", "战败"),
    ("LocalRewardPresentation", "Summary", 5, "DRAW", "平局"),
    ("LocalRewardPresentation", "Summary", 6, "VICTORY", "胜利"),
    ("LocalRewardPresentation", "Summary", 7,
     "Arena rewards are paid when the run ends.", "竞技场奖励将在本轮结束时发放。"),
    ("LocalRewardPresentation", "Summary", 8, "\n1 pack(s)", "\n1 个卡包"),
    ("LocalRewardPresentation", "Summary", 9, "\nDust +", "\n奥术之尘 +"),
    ("LocalRewardPresentation", "Summary", 11, "No rewards earned.", "未获得奖励。"),
    ("LocalRewardPresentation", "Summary", 12,
     "No gold or packs: the encounter ended before four turns.",
     "未获得金币或卡包：对局在 4 个回合前就结束了。"),
    ("LocalRewardPresentation", "Summary", 13,
     "No rewards: the encounter was interrupted.", "未获得奖励：对局被中断。"),
    ("LocalRewardPresentation", "Summary", 14,
     "No rewards: the encounter was conceded.", "未获得奖励：对局已认输。"),
    ("LocalRewardPresentation", "Summary", 15, "No gold earned.", "未获得金币。"),
    ("LocalRewardPresentation", "Summary", 16, "Completion +25", "完成对局 +25"),
    ("LocalRewardPresentation", "Summary", 18, "Victory +25", "胜利 +25"),
    ("LocalRewardPresentation", "Summary", 19,
     "/6 different cards played", "/6 张不同卡牌打出"),
    ("LocalRewardPresentation", "Summary", 20,
     "6 different cards played +10", "打出 6 张不同卡牌 +10"),
    ("LocalRewardPresentation", "Summary", 21,
     "/5 enemy minions defeated", "/5 个敌方随从被消灭"),
    ("LocalRewardPresentation", "Summary", 22,
     "5 enemy minions defeated +10", "消灭 5 个敌方随从 +10"),
    ("LocalRewardPresentation", "Summary", 24,
     "Won after dropping to ", "获胜，最低生命降至 "),
    ("LocalRewardPresentation", "Summary", 25, " Health +20", " 点生命 +20"),
    ("LocalRewardPresentation", "Summary", 27,
     "Minimum observed Health: ", "观察到的最低生命值："),
    ("LocalRewardPresentation", "Summary", 28,
     " (bonus at 1-10)", "（1-10 点时额外奖励）"),
    ("LocalRewardPresentation", "Summary", 30, "\n\nTotal: ", "\n\n合计："),
    ("LocalRewardPresentation", "Summary", 31, " gold", " 金币"),

    # 败北奖励提示
    ("LocalEconomy", "LossRewardDetails", 0,
     "Make a move on at least two turns to earn a loss reward.",
     "至少行动 2 个回合才能获得败北奖励。"),
    ("LocalEconomy", "LossRewardDetails", 1,
     "% of a full loss reward. Full rewards take 9 minutes and 5 turns with a move.",
     "% 的完整败北奖励。完整奖励需要 9 分钟并行动 5 个回合。"),
    ("LocalEconomy", "LossRewardDetails", 2,
     "Full loss reward earned.", "已获得完整败北奖励。"),

    # ------------------------------------------------------------ 主页按钮
    ("NativeHelpUI", "TickHelp", 3, "Stats", "统计"),

    # ------------------------------------------------------------ 节奏说明
    ("NativeProfileMenu", "PaceRow", 1, " h · half collection ~", " 小时 · 集齐半数收藏约 "),
    ("NativeProfileMenu", "PaceRow", 2, " h", " 小时"),
    ("NativeProfileMenu/<>c__DisplayClass105_1", "<ConfigurePaceTooltip>b__0", 0,
     "\nDeck estimate: one specific shipped meta deck bought from the shop by a new player (median quote)."
     "\nIncludes recipe fee and locked Core copies; match gold/dust only, no one-time grants."
     "\nGrant-only card prerequisites excluded."
     "\n50% wins, 6 games/hour; dust valued at half its amount in gold."
     "\nChange later under Options > Pace; earned progress is kept.",
     "\n卡组估算：一名新玩家从商店买下一套现成的主流卡组所需（取中位数）。"
     "\n含配方费用与锁定的核心卡牌副本；只计对局所得的金币 / 奥术之尘，不含一次性发放。"
     "\n仅靠发放获得的卡牌，其前置条件不计入。"
     "\n按 50% 胜率、每小时 6 局计算；奥术之尘按金币价值的一半折算。"
     "\n之后可在「选项 > 节奏」中更改；已获得的进度会保留。"),

    # ------------------------------------------------------------ 结算按钮/弹窗
    ("NativeRewardUI", "LayoutCard", 3, "REMATCH", "再来一局"),
    ("NativeRewardUI", "AttachDetailedButton", 1, "Details", "详情"),
    ("NativeRewardUI", "ShowDetails", 2, "DETAILED RESULTS", "详细战绩"),
    ("NativeRewardUI", "ShowDetails", 4, "BACK", "返回"),
    ("NativeRewardUI", "ShowDetails", 6, "CONTINUE", "继续"),
    ("NativeRewardUI", "ShowTierFallback", 1, "REWARDS SAVED", "奖励已保存"),
    ("NativeRewardUI", "ShowFallbackPopup", 3, "REWARDS SAVED", "奖励已保存"),
    ("NativeTierRewardStep", "Update", 2, "REWARDS SAVED", "奖励已保存"),
    ("NativeRewardUI", "ShowFallbackPopup", 4, "TRY ANIMATION AGAIN", "重播开包动画"),
    ("NativeRewardUI", "ShowSaveRetry", 1, "RESULT NOT SAVED", "战绩未保存"),
    ("NativeRewardUI", "ShowSaveRetry", 3, "RETRY SAVE", "重试保存"),
    ("NativeRewardUI", "ShowAckRetry", 1, "REWARD SAVE RETRY", "奖励保存重试"),
    ("NativeRewardUI", "ShowAckRetry", 3, "RETRY SAVE", "重试保存"),
    ("NativeRewardUI", "StyleNoItemsCard", 2, "FINISHED", "已完成"),

    # ------------------------------------------------------------ 商店职业筛选标签
    ("NativeShopTabs", ".cctor", 8, "Death Knight", "死亡骑士"),
    ("NativeShopTabs", ".cctor", 12, "Demon Hunter", "恶魔猎手"),
    ("NativeShopTabs", ".cctor", 16, "Druid", "德鲁伊"),
    ("NativeShopTabs", ".cctor", 20, "Hunter", "猎人"),
    ("NativeShopTabs", ".cctor", 24, "Mage", "法师"),
    ("NativeShopTabs", ".cctor", 28, "Paladin", "圣骑士"),
    ("NativeShopTabs", ".cctor", 32, "Priest", "牧师"),
    ("NativeShopTabs", ".cctor", 36, "Rogue", "潜行者"),
    ("NativeShopTabs", ".cctor", 40, "Shaman", "萨满祭司"),
    ("NativeShopTabs", ".cctor", 44, "Warlock", "术士"),
    ("NativeShopTabs", ".cctor", 48, "Warrior", "战士"),
]

# 硬编码卡名表：这些类里的 .cctor 逐条列出奖励/进度卡名，玩家在奖励界面看得到。
# 只在这几个类的静态构造里按「整串等于英文卡名」替换，避免误伤别处的同名文本。
CARDNAME_TYPES = {"LocalClassRewards", "LocalCardCatalog", "LocalCoreProgression"}
# 职业名不是卡名，且 LocalCardCatalog.ClassName 的返回值被 HeroClass 解析使用，绝不能改
CARDNAME_EXCLUDE = {
    "Mage", "Priest", "Warrior", "Paladin", "Hunter", "Druid",
    "Rogue", "Warlock", "Shaman", "Neutral",
}
