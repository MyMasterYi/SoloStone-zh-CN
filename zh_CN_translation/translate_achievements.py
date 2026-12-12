# -*- coding: utf-8 -*-
"""翻译成就系统的标题(Name)、条件(Condition)、简述(Summary)、分类名、子分类名"""
import json, re, io

# 成就 Name -> 中文标题（"title" 成对出现在 A(id, name, condition)）
NAME_ZH = {
    "Calculated.": "精打细算",
    "Out of Cards, Not Ideas": "手牌耗尽，脑力未尽",
    "Seven-Card Pickup": "七卡一扫",
    "Thanks, I’ll Take It From Here": "多谢，我来接手",
    "Mutually Assured Destruction": "同归于尽",
    "Aggressively Average": "平凡中的激进",
    "Call an Ambulance…": "快叫救护车……",
    "Fine, I’ll Do It Myself": "行，我自己来",
    "Absolutely Unnecessary": "完全没必要",
    "Death Knight — Grave Expenditure": "死亡骑士——墓穴开销",
    "Demon Hunter — Face Value": "恶魔猎手——打脸价值",
    "Druid — Ahead of the Curve": "德鲁伊——领先一步",
    "Hunter — Who’s a Good Boy?": "猎人——谁是好孩子？",
    "Mage — Final Exam": "法师——期末考试",
    "Paladin — Entry-Level Position": "圣骑士——入门岗位",
    "Priest — We Can Rebuild You": "牧师——我们能重塑你",
    "Rogue — Combo Meal": "潜行者——连击套餐",
    "Shaman — The Whole Band": "萨满——全员到齐",
    "Warlock — Damage Is a Resource": "术士——伤害是资源",
    "Warrior — Good Stats for the Cost": "战士——物超所值",
    "No Copies, No Problem": "没有复制，没有问题",
    "Creature Feature": "随从专场",
    "Words, Not Violence": "以言代武",
    "No Famous People": "没有名人",
    "Home Team": "主场作战",
    "Neutral Ground": "中立地带",
    "Small Ball": "小球战术",
    "Heavy Reading": "厚重大作",
    "One Expansion Stand": "单扩展包秀",
    "Perfect Curve": "完美曲线",
    "Respectfully, No.": "恕难从命",
    "From Downtown": "从远处制胜",
    "Armored Division": "装甲师团",
    "Untouchable": "不可触及",
    "One of Everything": "各得其所",
    "Family Reunion": "家族团聚",
    "Topdecking Is a Skill": "神抽是门技术",
    "Hostile Takeover": "敌意收购",
    "No Time to Explain": "没时间解释",
    "Running on Fumes": "油尽灯枯",
    "Population Boom": "人口爆炸",
    "Acceptable Losses": "可接受的损失",
    "No Touching": "禁止接触",
    "Chain Reaction": "连锁反应",
    "Power Trip": "权力之瘾",
    "Pocket-Sized Problem": "口袋大小的麻烦",
    "Not Today": "不是今天",
    "Special Delivery": "特快专递",
    "Borrowed Time": "借来的时间",
    "Return to Sender": "退回发件人",
    "A Hundred Good Games": "一百场好局",
    "Class Act": "职业典范",
    "Well Read": "博览群卡",
    "The Board Is a Workplace Hazard": "战场是工伤高发地",
    "The Complete Works": "全集收藏",
    "World Tour": "环球巡演",
    "Made to Measure": "量身定制",
    "Welcome to Legend": "欢迎来到传说",
    "Among the Hundred": "跻身百强",
    "There Can Be Only One": "独一无二",
    "Signed and Sealed": "签名盖章",
    "Diamond Standard": "钻石标准",
    "Golden Library": "黄金馆藏",
    "All That Glitters": "闪耀一切",
}

# Condition -> 中文（成就的详细条件描述，成对出现在 A(id, name, condition)）
CONDITION_ZH = {
    "Win with exactly 1 Health and 0 Armor after the final resolution.": "在最终结算后以恰好 1 点生命值、0 点护甲获胜。",
    "Win while both your deck and hand contain 0 cards after the final resolution.": "在最终结算后，牌库和手牌均为 0 张的情况下获胜。",
    "One spell you play destroys all seven enemy minions that were on board when it began resolving; none may leave through bounce, transform, control change, or silence-only removal.": "你用一张法术消灭结算开始时场上的全部七个敌方随从；任何随从都不得通过回手、变形、控制权变更或仅沉默移除而离场。",
    "A minion that first entered play under opposing control, then changed to your control, attacks and deals direct lethal to the opposing hero. It must be that same entity, not a generated copy.": "一个先进入对手控制、随后转为己方控制的随从，发起攻击并对敌方英雄造成直接致命伤害。必须是同一个实体，而非生成的复制。",
    "A single resolution destroys both heroes and ends the match in a natural draw. Turn-limit draws do not count.": "一次结算同时摧毁双方英雄，以自然平局结束对局。回合数上限导致的平局不计。",
    "Defeat a queued Diamond/Legend world NPC with a legal personal deck and sideboards containing only Free/Common cards.": "用一套只含免费/普通卡牌的合法个人卡组及备牌，击败排队中的钻石/传说世界 NPC。",
    "Begin your turn at 1–5 Health and 0 Armor against an enemy at 25+ Health, then win during that turn.": "在 1–5 点生命值、0 点护甲的情况下开始你的回合，对手生命值 25+，并在该回合内获胜。",
    "Deal lethal with your hero’s attack in a match where you played no minion cards. Summons from non-minion cards are allowed.": "在一场未打出任何随从牌的比赛中，用英雄的攻击造成致命伤害。由非随从牌召唤的随从是允许的。",
    "Win with a single damage event dealing at least 30 damage beyond the enemy hero’s remaining Health plus Armor. Prevented damage and destruction effects do not count.": "用一次伤害事件，对敌方英雄造成超出其剩余生命值与护甲之和至少 30 点的伤害并获胜。被减免的伤害和摧毁效果不计。",
    "Spend at least 30 Corpses in one match, then win.": "在一场比赛中消耗至少 30 具尸体，然后获胜。",
    "Your hero attacks on five different turns and delivers the final lethal attack.": "你的英雄在五个不同的回合发起攻击，并完成最后的致命一击。",
    "Reach at least 10 maximum Mana while the opponent has no more than 5 maximum Mana, then win. Temporary spendable Mana does not count.": "达到至少 10 点最大法力值，同时对手不超过 5 点最大法力值，然后获胜。临时的可花费法力值不计。",
    "A Beast from your starting deck survives an opposing turn on your board, then delivers lethal with at least 20 Attack.": "起始卡组中的一只野兽在你的场面上挺过对手的一个回合，随后以至少 20 点攻击力造成致命伤害。",
    "Cast ten spells in one turn, then win during that turn. Automatic recasts and effects that cast cards for you do not count as your plays.": "在一个回合内施放十个法术，并在该回合获胜。自动重施以及为你施放卡牌的效果不计入你的出牌。",
    "A Silver Hand Recruit delivers lethal with at least 15 Attack. It must still be a Recruit, not a transformed minion.": "一个白银之手新兵以至少 15 点攻击力造成致命伤害。它必须仍然是新兵，而非变形后的随从。",
    "Fall to 5 or less Health, subsequently restore at least 25 actual Health to your hero, and win at full Health. Armor and overhealing do not count.": "生命值降至 5 点或以下，随后为你的英雄实际恢复至少 25 点生命值，并在满血状态下获胜。护甲和过量治疗不计。",
    "Play and activate four Combo cards in one turn, then win. Unactivated Combo text does not count.": "在一个回合内打出并激活四张连击牌，然后获胜。未激活的连击效果不计。",
    "Control seven Totems at once, including each of the four basic Hero Power Totems, then win.": "同时控制七个图腾，包括四种基础英雄技能图腾各一个，然后获胜。",
    "Take at least 30 actual damage to your hero from your own cards or Hero Power during a match, then win at 10+ Health. Health payments are not damage.": "在一场比赛中，你的英雄因自己的卡牌或英雄技能受到至少 30 点实际伤害，然后在 10+ 生命值状态下获胜。生命值支付不算伤害。",
    "A Petrified Ogre from your starting deck awakens, survives a complete opposing turn while awake on your board, then delivers the match-winning lethal attack.": "起始卡组中的石化食人魔苏醒后，在你的场面上挺过一个完整对手回合，随后打出制胜的致命一击。",
    "Defeat a queued Diamond/Legend world NPC with no repeated base card identity anywhere in your starting main deck or sideboards. Cosmetic versions and equivalent reprints are the same identity.": "用起始主卡组和备牌中没有任何重复基础卡牌身份的卡组，击败排队中的钻石/传说世界 NPC。外观版本和等价重印视为同一身份。",
    "Defeat a queued Diamond/Legend world NPC with a legal personal starting deck and sideboards containing only minion cards.": "用只含随从牌的合法个人起始卡组和备牌，击败排队中的钻石/传说世界 NPC。",
    "Defeat a queued Diamond/Legend world NPC with no minion cards in your personal starting deck or sideboards. Summons from other card types are allowed.": "用个人起始卡组和备牌中不含随从牌的卡组，击败排队中的钻石/传说世界 NPC。由其他类型卡牌召唤的随从是允许的。",
    "Beat a queued Legend world NPC with no Legendary cards in your personal starting deck or sideboards.": "用个人起始卡组和备牌中不含传说卡牌的卡组，击败排队中的传说世界 NPC。",
    "Defeat a queued Diamond/Legend world NPC with no Neutral cards in your personal starting deck or sideboards.": "用个人起始卡组和备牌中不含中立卡牌的卡组，击败排队中的钻石/传说世界 NPC。",
    "Defeat a queued Diamond/Legend world NPC with only Neutral cards in your personal starting deck and sideboards. Your hero and starting Hero Power are exempt.": "用个人起始卡组和备牌中只含中立卡牌的卡组，击败排队中的钻石/传说世界 NPC。你的英雄和起始英雄技能除外。",
    "Defeat a queued Diamond/Legend world NPC with every card in your personal starting deck and sideboards costing at most 3 at base cost.": "用个人起始卡组和备牌中每张卡基础费用不超过 3 的卡组，击败排队中的钻石/传说世界 NPC。",
    "Defeat a queued Diamond/Legend world NPC with at least 15 cards in your starting main deck costing 7+ at base cost.": "用起始主卡组中至少有 15 张基础费用 7+ 卡牌的卡组，击败排队中的钻石/传说世界 NPC。",
    "Defeat a queued Diamond/Legend world NPC with at least 20 main-deck cards from one expansion; every other main-deck/sideboard card must be from that same expansion or Core.": "用至少有 20 张主卡组卡牌来自同一扩展包、其余主卡组/备牌卡牌也必须来自该扩展包或核心系列的卡组，击败排队中的钻石/传说世界 NPC。",
    "Defeat a queued Diamond/Legend world NPC with at least two starting main-deck cards at each base Mana cost from 1 through 7.": "用起始主卡组在基础费用 1 到 7 的每个费用上至少有两张卡牌的卡组，击败排队中的钻石/传说世界 NPC。",
    "Counter an opposing spell with a base cost of at least 8, then win. Redirecting, preventing damage, or removing its target does not count as countering it.": "反制一张基础费用至少 8 的敌方法术，然后获胜。转移、减免伤害或移除其目标不算反制。",
    "Begin your turn with no friendly minions and an opposing hero at 30+ Health plus Armor, then win during that turn.": "在没有友方随从、敌方英雄生命值与护甲之和 30+ 的情况下开始你的回合，并在该回合获胜。",
    "Gain 50 Armor in a match and win with at least 25 Armor remaining.": "在一场比赛中获得 50 点护甲，并以剩余至少 25 点护甲获胜。",
    "Win without your hero ever losing Health after the match began, against a Diamond/Legend NPC. Armor loss is allowed; player Health costs invalidate it.": "在对局开始后，你的英雄从未损失生命值的情况下，击败钻石/传说 NPC 并获胜。损失护甲是允许的；玩家生命值支付会使成就无效。",
    "Simultaneously control at least six minions that can represent six different minion types, then win. Each minion supplies at most one distinct type, including dual-type/All minions.": "同时控制至少六个能代表六种不同随从类型的随从，然后获胜。每个随从最多提供一种类型，包括双类型/全类型随从。",
    "Simultaneously control seven minions with different base card identities sharing one minion type, then win. Seven identical tokens do not count.": "同时控制七个拥有不同基础卡牌身份、共享同一种随从类型的随从，然后获胜。七个相同的衍生物不计。",
    "Begin your turn with an empty hand; the normal turn-start draw is a spell you immediately play as your first action, and that spell deals direct lethal. No additional draws or intervening player actions.": "以空手牌开始你的回合；常规的回合开始抽牌是一张你作为第一个动作立即打出的法术，且该法术造成直接致命伤害。无额外抽牌或介入的玩家操作。",
    "Simultaneously control three minion entities that first entered play under opposing control and subsequently changed to your control, then win. Generated copies do not count.": "同时控制三个先进入对手控制、随后转为己方控制的随从实体，然后获胜。生成的复制不计。",
    "Win before your fifth turn begins against a queued Diamond/Legend NPC. A genuine lethal or NPC concession qualifies; the normal short-match currency rule stays independent.": "在第五个回合开始前，击败排队中的钻石/传说 NPC。真正的致命一击或 NPC 认输均符合条件；常规的短对局货币规则保持独立。",
    "Take at least 10 actual fatigue damage to your hero during a match and win. Prevented damage and damage absorbed entirely by Armor do not count.": "在一场比赛中，你的英雄受到至少 10 点实际疲劳伤害并获胜。被减免的伤害和完全由护甲吸收的伤害不计。",
    "Summon 15 friendly minions in one turn, then win. Each entry into play counts, including resummons; transform and control change do not.": "在一个回合内召唤 15 个友方随从，然后获胜。每次进场都计数，包括重新召唤；变形和控制权变更不计。",
    "Your own effects destroy at least seven friendly minions during one turn, then you win. Combat deaths from attacking and enemy-caused deaths do not count.": "你自己的效果在一个回合内摧毁至少七个友方随从，然后获胜。攻击造成的战斗死亡和敌方造成的死亡不计。",
    "One spell you play Freezes at least five enemy minions that were not already Frozen, then you win during that turn.": "你用一张法术冻结至少五个原本未被冻结的敌方随从，然后在该回合获胜。",
    "Resolve eight friendly Deathrattles from at least four different minion entities in one turn, then win. Each Deathrattle activation counts once; suppressed Deathrattles do not count.": "在一个回合内，结算至少四个不同随从实体产生的八个友方亡语，然后获胜。每次亡语触发只计一次；被压制的亡语不计。",
    "Deal at least 20 damage to the opposing hero with your Hero Power during a match, then win. Hero attacks, spawned minions, and delayed independent enchantments do not count.": "在一场比赛中，用你的英雄技能对敌方英雄造成至少 20 点伤害，然后获胜。英雄攻击、生成的随从和延迟的独立附魔不计。",
    "An attacking minion with exactly 1 Attack deals exact lethal to the opposing hero. Triggered damage or another effect finishing the opponent does not qualify.": "一个恰好 1 点攻击力的攻击随从，对敌方英雄造成精确致命伤害。触发伤害或其他效果终结对手的不算。",
    "A friendly minion that returned via Reborn survives the following opposing turn, then delivers a lethal attack. A different copy, resurrection, or transformation does not count.": "一个通过复生返回的友方随从挺过接下来的对手回合，随后打出致命一击。不同的复制、复活或变形不计。",
    "Your card effects cause the opponent to attempt at least three draws into a full hand in one turn, burning those cards, then you win. Enemy-initiated draws do not count.": "你的卡牌效果使对手在一个回合内至少三次在手牌已满时尝试抽牌（爆牌），然后获胜。敌方主动的抽牌不计。",
    "Win during an actual extra turn granted to you by a card effect. Ordinary skipped opponent actions or an opponent concession before the extra turn starts do not count.": "在卡牌效果授予你的真正额外回合中获胜。普通的跳过对手行动，或额外回合开始前对手认输不计。",
    "A spell that previously belonged to the opposing hand or deck and was actually transferred to you deals direct lethal. Created copies and stolen-minion attacks do not qualify.": "一张原本属于对手手牌或牌库、并实际转移到你手中的法术，造成直接致命伤害。创建的复制和偷来的随从攻击不算。",
    "Win 100 eligible world matches over your career. Losses never reset progress.": "在你的职业生涯中赢得 100 场合格的世界比赛。失败不会重置进度。",
    "Win ten eligible world matches with each of the eleven starting hero classes. Later hero transformations do not change class credit.": "用十一个起始英雄职业各赢得十场合格的世界比赛。之后的英雄变身不会改变职业计分。",
    "Play 250 different collectible base card identities across eligible matches. Equivalent reprints and premium versions count once; tokens and automatic casts do not count.": "在合格比赛中使用 250 种不同的可收藏基础卡牌身份。等价重印和高级版本只计一次；衍生物和自动施放不计。",
    "Defeat 1,000 enemy minions across eligible matches. Credit only deaths caused by your attacks/effects; one death occurrence counts once, and revived minions can die again. Enemy sacrifices, hand burns, bounces, and control changes do not count.": "在合格比赛中击败 1,000 个敌方随从。只有由你的攻击/效果造成的死亡才计分；一次死亡只计一次，复活的随从可以再次死亡。敌方献祭、手牌爆牌、回手和控制权变更不计。",
    "Own a playable set of every collectible card in one supported non-Core expansion. Combine owned premium/normal copies up to each card’s playable limit; exclude tokens and temporarily loaned cards.": "拥有一个受支持的非核心扩展包中每张可收藏卡牌的可玩齐套。将拥有的高级/普通复制合并至每张卡的可玩上限；排除衍生物和临时借用卡。",
    "Defeat 25 different named world NPC identities. Names changing and rematches do not add distinct opponents.": "击败 25 个不同的具名世界 NPC 身份。改名和重赛不会增加不同的对手。",
    "Beat a queued Diamond/Legend NPC using a personal deck containing at least ten different card identities you previously crafted and still own. The deck must use those identities; copying an imported recipe does not bypass ownership checks.": "用一套包含至少十种你此前合成且仍拥有的不同卡牌身份的个人卡组，击败排队中的钻石/传说 NPC。卡组必须使用这些身份；复制导入的配方不会绕过拥有权检查。",
    "Reach Legend for the first time.": "首次达到传说。",
    "Finish a settled ranked match at Legend rank 100 or better for the first time.": "首次以传说排名 100 或更佳完成一场已结算的排位比赛。",
    "Finish a settled ranked match at Legend rank 1 for the first time.": "首次以传说排名第 1 完成一场已结算的排位比赛。",
    "Unlock your first Signature card through card mastery.": "通过卡牌精通解锁你的第一张签名卡。",
    "Unlock your first Diamond card through card mastery.": "通过卡牌精通解锁你的第一张钻石卡。",
    "Unlock 50 Golden cards through card mastery.": "通过卡牌精通解锁 50 张金色卡牌。",
    "Win an eligible match of at least four turns with a personal deck whose every card is premium.": "用一套每张卡都是高级版本的个人卡组，赢得一场至少四个回合的合格比赛。",
}

# Summary（一行简述，出现在 LocalAchievementFeats.cs 的 R(id, points, summary)）
SUMMARY_ZH = {
    "Win 100 eligible world matches.": "赢得 100 场合格的世界比赛。",
    "Win 10 eligible matches with each of the 11 classes.": "用 11 个职业各赢得 10 场合格比赛。",
    "Defeat 1,000 enemy minions.": "击败 1,000 个敌方随从。",
    "Defeat 25 different named world NPCs.": "击败 25 个不同的具名世界 NPC。",
    "Reach Legend for the first time.": "首次达到传说。",
    "Finish a ranked match at Legend 100 or better.": "以传说排名 100 或更佳完成一场排位比赛。",
    "Finish a ranked match at Legend 1.": "以传说排名第 1 完成一场排位比赛。",
    "Win with exactly 1 Health and 0 Armor.": "以恰好 1 点生命值、0 点护甲获胜。",
    "Win with an empty deck and an empty hand.": "以空牌库和空手牌获胜。",
    "One spell destroys seven enemy minions.": "一张法术摧毁七个敌方随从。",
    "A stolen enemy minion deals the lethal attack.": "一个偷来的敌方随从造成致命一击。",
    "Destroy both heroes at once for a natural draw.": "同时摧毁双方英雄，形成自然平局。",
    "Beat a Diamond/Legend NPC with only Free/Common cards.": "只用免费/普通卡牌击败钻石/传说 NPC。",
    "Start a turn at 1–5 Health against 25+ and win that turn.": "以 1–5 点生命值对抗 25+ 生命值开始回合，并在该回合获胜。",
    "Win with a hero attack after playing no minion cards.": "未打出随从牌的情况下，用英雄攻击获胜。",
    "Win with one hit of 30+ overkill damage.": "用一次 30+ 溢出伤害获胜。",
    "Counter an enemy spell costing 8+, then win.": "反制一张 8+ 费用的敌方法术，然后获胜。",
    "Win from an empty board against 30+ Health in one turn.": "在空场对抗 30+ 生命值的情况下，一个回合内获胜。",
    "Gain 50 Armor and win with 25+ Armor left.": "获得 50 点护甲，并以剩余 25+ 护甲获胜。",
    "Beat a Diamond/Legend NPC without losing Health.": "不损失生命值击败钻石/传说 NPC。",
    "Control six minions of six different types, then win.": "控制六种不同随从类型的六个随从，然后获胜。",
    "Control seven different minions of one type, then win.": "控制同一类型的七个不同随从，然后获胜。",
    "Topdeck a spell into an empty hand and deal lethal with it.": "空手牌时神抽一张法术，并用它造成致命伤害。",
    "Control three stolen enemy minions at once, then win.": "同时控制三个偷来的敌方随从，然后获胜。",
    "Beat a Diamond/Legend NPC before your fifth turn.": "在第五个回合前击败钻石/传说 NPC。",
    "Take 10 fatigue damage and win.": "受到 10 点疲劳伤害并获胜。",
    "Summon 15 minions in one turn, then win.": "一个回合内召唤 15 个随从，然后获胜。",
    "Destroy seven of your own minions in one turn, then win.": "一个回合内摧毁七个己方随从，然后获胜。",
    "Freeze five enemy minions with one spell and win that turn.": "用一张法术冻结五个敌方随从，并在该回合获胜。",
    "Trigger eight Deathrattles in one turn, then win.": "一个回合内触发八个亡语，然后获胜。",
    "Deal 20 Hero Power damage to the enemy hero, then win.": "用英雄技能对敌方英雄造成 20 点伤害，然后获胜。",
    "A 1-Attack minion deals exact lethal.": "一个 1 点攻击力的随从造成精确致命伤害。",
    "A Reborn minion survives a turn, then attacks for lethal.": "一个复生随从挺过一个回合，随后攻击造成致命伤害。",
    "Burn three enemy cards in one turn, then win.": "一个回合内爆掉三张敌方卡牌，然后获胜。",
    "Win during an extra turn.": "在额外回合中获胜。",
    "A spell taken from the opponent deals lethal.": "一张从对手处获得的法术造成致命伤害。",
    "Spend 30 Corpses in one match, then win.": "一场比赛中消耗 30 具尸体，然后获胜。",
    "Attack with your hero on five turns and deal lethal.": "用英雄在五个回合发起攻击并造成致命伤害。",
    "Reach 10 Mana while the enemy has 5 or less, then win.": "达到 10 点法力值，而对手不超过 5 点，然后获胜。",
    "A starting-deck Beast deals lethal with 20+ Attack.": "起始卡组中的野兽以 20+ 攻击力造成致命伤害。",
    "Cast ten spells in one turn and win that turn.": "一个回合内施放十个法术，并在该回合获胜。",
    "A Silver Hand Recruit deals lethal with 15+ Attack.": "一个白银之手新兵以 15+ 攻击力造成致命伤害。",
    "Drop to 5 Health, heal 25, win at full Health.": "生命值降至 5 点，治疗 25 点，以满血获胜。",
    "Activate four Combos in one turn, then win.": "一个回合内激活四次连击，然后获胜。",
    "Control seven Totems including all four basics, then win.": "控制七个图腾（含全部四个基础图腾），然后获胜。",
    "Take 30 self-damage, then win at 10+ Health.": "受到 30 点自我伤害，然后以 10+ 生命值获胜。",
    "An awakened Petrified Ogre deals the winning attack.": "一个苏醒的石化食人魔打出制胜一击。",
    "Beat a Diamond/Legend NPC with a singleton deck.": "用单张卡组击败钻石/传说 NPC。",
    "Beat a Diamond/Legend NPC with only minion cards.": "只用随从牌击败钻石/传说 NPC。",
    "Beat a Diamond/Legend NPC with no minion cards.": "不用随从牌击败钻石/传说 NPC。",
    "Beat a Legend NPC with no Legendary cards.": "不用传说卡牌击败传说 NPC。",
    "Beat a Diamond/Legend NPC with no Neutral cards.": "不用中立卡牌击败钻石/传说 NPC。",
    "Beat a Diamond/Legend NPC with only Neutral cards.": "只用中立卡牌击败钻石/传说 NPC。",
    "Beat a Diamond/Legend NPC with only 0–3 Cost cards.": "只用 0–3 费用卡牌击败钻石/传说 NPC。",
    "Beat a Diamond/Legend NPC with 15+ cards costing 7+.": "用 15+ 张 7+ 费用卡牌击败钻石/传说 NPC。",
    "Beat a Diamond/Legend NPC with a one-expansion deck.": "用单扩展包卡组击败钻石/传说 NPC。",
    "Beat a Diamond/Legend NPC with two cards at each Cost 1–7.": "用费用 1–7 各两张的卡组击败钻石/传说 NPC。",
    "Beat a Diamond/Legend NPC with ten cards you crafted.": "用十张你合成的卡牌击败钻石/传说 NPC。",
    "Play 250 different collectible cards.": "使用 250 张不同的可收藏卡牌。",
    "Own a full playable set of one expansion.": "拥有一个扩展包的完整可玩齐套。",
    "Unlock your first Signature through card mastery.": "通过卡牌精通解锁你的第一张签名卡。",
    "Unlock your first Diamond through card mastery.": "通过卡牌精通解锁你的第一张钻石卡。",
    "Unlock 50 Golden cards through card mastery.": "通过卡牌精通解锁 50 张金色卡牌。",
    "Win with a personal deck containing only premium cards.": "用只含高级卡牌的个人卡组获胜。",
}

# 分类名和子分类名
CATEGORY_ZH = {
    "Progression": "进度",
    "Gameplay": "玩法",
    "Classes": "职业",
    "Deckbuilding": "构筑",
    "Collection": "收藏",
}

SUBCATEGORY_ZH = {
    "Career": "生涯",
    "Ranked": "排位",
    "Dungeon Run": "地下城冒险",
    "Signature Feats": "标志性壮举",
    "Match Feats": "对局壮举",
    "Class Challenges": "职业挑战",
    "Deck Challenges": "卡组挑战",
    "Library": "馆藏",
}

# 地下城冒险相关
DUNGEON_ZH = {
    "Azari, the Devourer": "吞噬者阿扎里",
    "King Togwaggle": "托瓦格尔国王",
    "The Darkness": "黑暗之主",
    "Vustrasz the Ancient": "远古巨龙弗斯特拉兹",
    "Xol the Unscathed": "毫发无伤的索尔",
}

# 地下城成就标题/描述
DUNGEON_FEAT_ZH = {
    "Clear Dungeon Run as": "以%s通关地下城冒险",
    "Clear Dungeon Run with all nine classes.": "用全部九个职业通关地下城冒险。",
    "Defeat": "击败",
    "as the final boss of Dungeon Run.": "作为地下城冒险的最终首领。",
    "Defeat all five Dungeon Run final bosses across your clears.": "在你的通关过程中击败全部五个地下城冒险最终首领。",
    "Clear Dungeon Run after tying a boss fight in that run.": "在该次冒险中与首领战打平后通关地下城冒险。",
    "Clear Dungeon Run three times with the same class.": "用同一个职业通关地下城冒险三次。",
}
DUNGEON_FEAT_TITLE_ZH = {
    "Dungeon Run: All Classes": "地下城冒险：全部职业",
    "Dungeon Run: All Final Bosses": "地下城冒险：全部最终首领",
    "Dungeon Run: Second Chance": "地下城冒险：第二次机会",
    "Dungeon Run: Back for More": "地下城冒险：再度归来",
}

def translate_file(path, replacements):
    """对文件做精确字符串替换"""
    text = io.open(path, 'r', encoding='utf-8').read()
    count = 0
    for en, zh in replacements.items():
        if en in text:
            text = text.replace(en, zh)
            count += 1
    io.open(path, 'w', encoding='utf-8').write(text)
    return count

# 1. LocalAchievements.cs：Name + Condition
n1 = translate_file('plugin/LocalAchievements.cs', NAME_ZH)
n2 = translate_file('plugin/LocalAchievements.cs', CONDITION_ZH)
# 地下城 boss 名和地下城成就
n3 = translate_file('plugin/LocalAchievements.cs', DUNGEON_ZH)
print(f'LocalAchievements.cs: Name {n1} 条, Condition {n2} 条, 地下城boss {n3} 条')

# 2. LocalAchievementFeats.cs：分类名、子分类名、Summary
n4 = translate_file('plugin/LocalAchievementFeats.cs', SUMMARY_ZH)
n5 = translate_file('plugin/LocalAchievementFeats.cs', CATEGORY_ZH)
n6 = translate_file('plugin/LocalAchievementFeats.cs', SUBCATEGORY_ZH)
print(f'LocalAchievementFeats.cs: Summary {n4} 条, 分类 {n5} 条, 子分类 {n6} 条')
