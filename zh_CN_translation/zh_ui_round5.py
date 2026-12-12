# -*- coding: utf-8 -*-
"""
第五轮补译：按第六版实机截图。
全部为【显示文案】，已用 ilmi 逐条确认不参与 op_Equality/op_Inequality 比较。
注意：以下均为【显示常量】；存档里的数据键（Bronze/Silver/EPIC/CardBack/Token/npc.n.*）
和跨方法配对键（Loaner: ）一律不动。
"""
ROUND5 = [
    # ---- 商店卡组套件弹窗（NativeShop.AskDeckKit / NativeShopKitText.Body）----
    # #0 'solostone-kit-'、#4~#6 是 id/日志前缀，不动
    ("NativeShop", "AskDeckKit", 1, "DECK KIT", "卡组套件"),
    ("NativeShop", "AskDeckKit", 2, "USE KIT", "使用套件"),
    ("NativeShop", "AskDeckKit", 3, "PAY FULL", "全额支付"),
    ("NativeShopKitText", "Body", 1, "USE KIT: pay ", "使用套件：支付 "),
    ("NativeShopKitText", "Body", 2, " gold, the kit covers up to ", " 金币，套件最多抵扣 "),
    ("NativeShopKitText", "Body", 3, ".\nPAY FULL: pay ", "。\n全额支付：支付 "),
    ("NativeShopKitText", "Body", 4, " gold and keep the kit for another deck.", " 金币，并把套件留到另一套卡组使用。"),

    # ---- 配方玩法指南页签（NativeRecipeGuideText..cctor）----
    ("NativeRecipeGuideText", ".cctor", 0, "STRATEGY", "思路"),
    ("NativeRecipeGuideText", ".cctor", 1, "MULLIGAN", "起手留牌"),

    # ---- 报告问题弹窗（NativeReportMenu.Build / NativeReportText）----
    # 点分 id（report.* / GLOBAL_BUTTON_CLOSE）不动，只译显示标签
    ("NativeReportMenu", "Build", 2, "REPORT AN ISSUE", "报告问题"),
    ("NativeReportMenu", "Build", 5, "SAVE ZIP", "打包存档"),
    ("NativeReportMenu", "Build", 7, "PREVIEW REPORT", "预览报告"),
    ("NativeReportMenu", "Build", 8, "Preparing...", "准备中……"),
    ("NativeReportMenu", "Build", 11, "COPY PATH", "复制路径"),
    ("NativeReportMenu", "Build", 14, "CLOSE", "关闭"),
    ("NativeReportText", "IncludeSaveLabel", 0, "INCLUDE MY SAVE: OFF", "包含我的存档：关"),
    ("NativeReportText", "IncludeSaveLabel", 1, "INCLUDE MY SAVE: ON", "包含我的存档：开"),
    ("NativeReportText", "get_DiscordLabel", 0, "#BUG-REPORTS (COMING SOON)", "#BUG-REPORTS（即将开放）"),
    ("NativeReportText", "get_DiscordLabel", 1, "OPEN DISCORD", "打开 Discord"),

    # ---- 奖励已保存弹窗：漏译的一句（另两处同句已译）----
    ("NativeTierRewardStep", "Update", 3,
     "\n\nYour rewards are already in your profile.",
     "\n\n你的奖励已经存入档案。"),

    # ---- 详细战绩：品质名 / 数量乘号 / 尘 / 胜场 ----
    # PremiumName 是 int->显示名 的纯映射，存档里存的是数字（<Premium>），不参与比较
    ("LocalResultsReceipt", "PremiumName", 0, "Golden", "金色"),
    ("LocalResultsReceipt", "PremiumName", 1, "Diamond", "钻石"),
    ("LocalResultsReceipt", "PremiumName", 2, "Signature", "签名"),
    # b__57_2 / b__57_4 / b__57_5：显示拼接
    ("LocalResultsReceipt/<>c", "<get_ProgressionText>b__57_2", 1, " x", " ×"),
    ("LocalResultsReceipt/<>c", "<get_ProgressionText>b__57_2", 2, " dust", " 奥术之尘"),
    ("LocalResultsReceipt/<>c", "<get_ProgressionText>b__57_4", 1, " x", " ×"),
    ("LocalResultsReceipt/<>c", "<get_ProgressionText>b__57_5", 3, " wins", " 胜"),
    # ProgressionSummary 里对应的品质前缀（同样纯显示）
    ("LocalProfile/<>c", "<ProgressionSummary>b__254_2", 0, " x", " ×"),
    ("LocalProfile/<>c", "<ProgressionSummary>b__254_4", 0, "Golden ", "金色 "),
    ("LocalProfile/<>c", "<ProgressionSummary>b__254_4", 1, "Diamond ", "钻石 "),
    ("LocalProfile/<>c", "<ProgressionSummary>b__254_4", 2, "Signature ", "签名 "),
    ("LocalProfile/<>c", "<ProgressionSummary>b__254_4", 3, " x", " ×"),
    ("LocalProfile/<>c", "<ProgressionSummary>b__254_4", 4, " dust", " 奥术之尘"),
    # #0 'golden' 是 op_Equality 比较键，绝不译；只译显示前缀 #1/#2
    ("LocalProfile/<>c", "<ProgressionSummary>b__254_5", 1, "Honored ", "荣耀的 "),
    ("LocalProfile/<>c", "<ProgressionSummary>b__254_5", 2, "Golden ", "金色 "),
]
