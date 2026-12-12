# -*- coding: utf-8 -*-
"""翻译 Recipe/Deck 玩法描述 + 卡组名/配方名 + 商店其余 Description。"""

# 卡组玩法描述（作者原创长句）—— key 为英文原文，value 为中文
DECK_DESC_ZH = {
    "Hatch The Egg of Khelos through repeated deaths. Turn small bodies into cards with Sawbones, then repeat dead minions' Deathrattles.":
        "通过反复死亡孵化凯罗斯之卵。用外科医生把小随从变成卡牌，再反复触发死亡随从的亡语。",
    "Build toward Deathwing while reviving Bwonsamdi. Healing, Corpses and a second life from Husk keep the game going.":
        "在复活邦桑迪的同时为死亡之翼铺路。治疗、尸体和外壳带来的第二条命让对局持续下去。",
    "Send the deck to the Void with Irida Sinseeker, then recover resources and grow each Void Soul into a larger Demon.":
        "用伊里达·寻罪者把牌库送入虚空，再回收资源，把每个虚空之魂养成更大的恶魔。",
    "Build a chain of returning Deathrattle minions. Felbat brings back Felhunters, while Herald cards power up Azshara and Deathwing.":
        "构建一条不断归来的亡语随从链。魔蝠召回地狱猎犬，而信使卡牌强化艾萨拉和死亡之翼。",
    "Attack with your hero to grow Infest the Scullery, then combine big summons with Druid ramp and Dragons.":
        "用你的英雄攻击来养大「虫群侵扰」，再把大型召唤与德鲁伊跳费和龙结合。",
    "Ramp into Merithra of the Dream, hold her through 25 Mana of spending, then unload discounted Dragons.":
        "跳费到梦境之梅莉瑟拉，撑过 25 点法力的消耗，然后倾泻被减费的巨龙。",
    "Use cheap minions and the Windrunner sisters to push damage. Tripwires add repeated burn and fresh Beasts as you draw.":
        "用低费随从和风行者姐妹抢血。绊索在你抽牌时不断追加直伤和新的野兽。",
    "Play Dragons to turn Stonetalon Striker and Ebonscale Scout into larger Dragons in your hand. Scout becomes both a threat and a burst of damage.":
        "打出龙牌，把手牌的「石爪突击者」和「乌鳞斥候」变成更大的龙。斥候既是威胁也是一波爆发。",
    "Collect cheap spells, add Spell Damage, then combine Contraband Wands with Story of the Waygate for a burst turn.":
        "囤低费法术、堆法伤，再把「违禁魔杖」与「时空之门的故事」结合，打出一波爆发。",
    "Jailhouse Manastorm makes every spell summon a minion. Survive first, then turn removal and generated spells into a new board.":
        "「狱中法力风暴」让每个法术都召唤一个随从。先活下来，再把解牌和衍生的法术变成新场面。",
    "Build layers of Divine Shields and Auras. Beatrix fills the deck with a chosen recruit, and Gelbin brings several Auras into play.":
        "层层叠加圣盾和光环。碧翠丝用选定的新兵填满牌库，格尔宾则把多个光环带进场。",
    "Copy Hand of Infinity's huge weapon Attack onto Bloodsail Raider. Judgment can spread the Raider's stats across a board that is ready to attack.":
        "把「无限之手」巨额的武器攻击复制到血帆海盗上。「审判」能把海盗的身材铺满整个蓄势待攻的场面。",
    "Complete Reach Equilibrium with Holy and Shadow spells. Give the combined reward Reborn, then repeat its damage Deathrattles.":
        "用神圣与暗影法术完成「抵达均衡」。给合体奖励加上复生，再反复触发它的伤害亡语。",
    "Upgrade your Hero Power with Imbue, survive with healing, then link Medivh the Hallowed, Atiesh the Greatstaff and Karazhan the Sanctum.":
        "用灌注升级你的英雄技能，靠治疗存活，再把「神圣的麦迪文」「艾提耶什法杖」和「圣所卡拉赞」串联起来。",
    "Aya, Lotus Kingpin supplies counterfeit Coins. Use cheap spells to set up large turns, with extra resources and a sudden Health cut.":
        "「莲花帮头目阿雅」提供伪造的硬币。用低费法术铺垫大回合，附带额外资源和一次突然的生命削减。",
    "Hide your pressure behind Stealth, develop Herald payoffs, then use Garona or Deathwing to close the game.":
        "把压力藏在潜行之后，铺开信使的收益，再用迦罗娜或死亡之翼终结比赛。",
    "Cast spells to transform your power cards. Mug'Zee supplies a spell-focused Hero Power while Tiny Pal adds elemental ammunition.":
        "施放法术来转化你的核心牌。「大头泽」提供以法术为核心的英雄技能，小帕则补充元素弹药。",
    "Combine Zee's doubled Battlecries with Herald cards, then unleash an upgraded Deathwing.":
        "把泽的双倍战吼与信使卡牌结合，再释放强化过的死亡之翼。",
    "Build a large hand and improve Deathwing. Godfrey saves overdrawn cards, while Annihilation pulls stored Demons into battle.":
        "做大手牌并强化死亡之翼。戈弗雷保住超抽的牌，而「湮灭」把储备的恶魔拉进战场。",
    "Break the Egg of Khelos until it hatches a 20/20 Taunt. Copy useful Deathrattles with Archdruid of Thorns, then repeat them with Umbra.":
        "打碎凯罗斯之卵，直到孵出 20/20 的嘲讽。用荆棘大德鲁伊复制有用的亡语，再用安布拉反复触发。",
    "Curve out with Dragons and Cannoneers. Torch clears blockers, and Warptooth turns small self-damage into a large threat.":
        "用龙和炮手按曲线铺场。「火炬」清掉挡路者，而「扭曲之牙」把微小的自伤变成一个巨大的威胁。",
    "Build Cannoneers, boost their shots with Pirate support and make Hand Cannon fire them again.":
        "养成炮手，用海盗支援强化炮击，再让「手炮」再次开火。",
    "Pull spell after spell out of Timelooper Toki, Frantic Forger and Tricksy Improviser, then let Jailhouse Manastorm turn every spell into a minion.":
        "从「时光循环者托奇」「狂乱锻造师」和「诡计即兴者」手中源源不断抽法术，再让「狱中法力风暴」把每个法术变成随从。",
    "Discover 8 cards to finish The Forbidden Sequence, then let The Origin Stone play every option you did not pick.":
        "发现 8 张牌来完成「禁忌序列」，再让「起源之石」打出你所有没选的选项。",
    "A 40-card deck with ten Rafaams. Survive with board clears and Taunts, play the nine past Rafaams, then Timethief Rafaam destroys the enemy hero.":
        "一套带十张拉法姆的 40 卡牌库。靠清场和嘲讽存活，打出九个过去的拉法姆，最后由「盗时者拉法姆」摧毁敌方英雄。",
    "Fill the board with sticky Undead. Build Corpses through trades, then use Grave Strength to turn your small minions into a finish.":
        "用难缠的亡灵铺满场面。通过交换积攒尸体，再用「墓穴之力」把小型随从化为终结。",
    "Make Bonechill Stegodon Deathrattles deal repeated damage. High Cultist Herenn starts the chain, and Endbringer Umbra adds more triggers.":
        "让「骨寒剑龙」的亡语反复造成伤害。高阶教徒赫伦开启链条，末日使者安布拉追加更多触发。",
    "Trade, heal and clear until your Dragons can take over. Large mana turns turn a defensive opening into repeated late pressure.":
        "交换、治疗、清场，直到你的龙接管比赛。高费回合把防守开局转化为反复的后期压制。",
    "Turn card draws into Demons and repeated Hero Power shots. Mana refunds keep the chain moving while you work through the portals.":
        "把抽牌变成恶魔和反复的英雄技能射击。法力返还让链条持续运转，同时你逐扇穿过传送门。",
    "A minion-free deck turns spells into pressure and discounted Demons. Complete the portals for a buffed Broxigar finish.":
        "一套无随从的卡组，把法术化为压制和被减费的恶魔。完成传送门，迎来强化过的布洛克斯终结。",
    "Use Dormant minions and Dragons to discount large threats. Keep attacking, then refill after a busy turn of trades.":
        "用休眠随从和龙来减费大型威胁。持续进攻，在一轮繁忙交换后重新铺场。",
    "Survive five turns, then jump to ten mana with Chef Neth'rek. Draw the oversized minions shuffled in by Azshara's Triumph.":
        "活过五回合，再用厨师内斯雷克跳到十费。抽到由「艾萨拉的凯旋」洗入的超大随从。",
    "Ramp into Briarspawn Drake, then copy it with Zin-Azshari. Turn attacks on small enemy minions into damage to their hero.":
        "跳费到「荆棘雏龙」，再用辛-艾萨里复制它。把对小随从的攻击转化为对敌方英雄的伤害。",
    "Cast Nature spells to grow your Hero Power's Treants. Keep rebuilding boards, then turn surviving minions into large attackers.":
        "施放自然法术来养大英雄技能的树人。不断重建场面，再把幸存的随从变成大型打手。",
    "Upgrade your future Animal Companions into larger Beasts. Talya Earthstrider turns later summons into repeated wide boards.":
        "把你未来的「动物伙伴」升级成更大的野兽。塔莉娅·踏地者把后续召唤变成反复的铺场。",
    "Play Beasts with four different Attack values to complete The Food Chain. Use its reward to build a discounted follow-up board.":
        "打出四种不同攻击力的野兽来完成「食物链」。用其奖励铺出一片被减费的后续场面。",
    "Draw and discount Magmaw, then buff its many appendages. Supreme Dinomancy turns a steady stream of Beasts into large attackers.":
        "抽到并减费玛格玛，再强化它的众多附肢。「至高恐龙术」把源源不断的野兽变成大型打手。",
    "Concentrate Hero Power buffs on Magma Hound, then copy it. A safe Rush attack turns its huge Attack into damage across enemy targets.":
        "把英雄技能的增益集中在岩浆猎犬上，再复制它。一次安全的突袭攻击把它的巨额攻击力撒向敌方目标。",
    "Discount and copy Ebonscale Scout for a direct-damage turn. Niri of the Crater and Chrono-Lord Deios multiply the payoff.":
        "减费并复制乌鳞斥候，迎来直伤回合。「陨坑的妮芮」和「时光领主迪欧斯」把收益成倍放大。",
    "Upgrade and discount your Leylines over several turns. Turn that setup into repeated summons, cheap draws or excess damage.":
        "花几个回合升级并减费你的地脉。把这种铺垫转化为反复的召唤、廉价的抽牌或溢出的伤害。",
    "Imbue your Hero Power for more Wisps and split damage. Trade your small bodies until Aessina can deliver the finishing burst.":
        "灌注英雄技能以获得更多小精灵和分裂伤害。交换你的小型随从，直到艾希娜打出收尾的爆发。",
    "Flood the board with cheap minions, then let Warden Maiev grow them. Shields help your attackers survive long enough to finish.":
        "用低费随从铺满场面，再让典狱官玛维把它们养大。圣盾帮你的打手撑到终结那一刻。",
    "Force extra draws with Prize Vendor while healing and clearing. Empty the enemy deck, then let repeated draws deal fatigue damage.":
        "在治疗和清场的同时用奖品商人强加额外抽牌。清空敌方牌库，再让反复抽牌造成疲劳伤害。",
    "Recruit Captured Archmage copies until their Deathrattles awaken. Repeat the damage with Endbringer Umbra to close the game.":
        "招募「被俘大法师」的复制体，直到它们的亡语苏醒。用末日使者安布拉重复伤害，终结比赛。",
    "Summon Murloc swarms to repeat Dive the Golakka Depths. Permanent buffs make each new wave larger than the last.":
        "召唤鱼人集群，反复触发「潜入格尔拉卡深渊」。永久增益让每一波都比上一波更大。",
    "Permanently improve your Silver Hand Recruits, then summon more. Arator the Redeemer doubles a ready board into a finishing threat.":
        "永久强化你的白银之手新兵，再召唤更多。「救赎者阿拉托」把成型的场面翻倍成终结威胁。",
    "Imbue your Hero Power and shuffle Dragon portals. Selective draws turn the portals into larger boards that keep coming back.":
        "灌注英雄技能并洗入龙之传送门。有选择的抽牌把传送门变成不断回归的更大场面。",
    "Start at forty Health with copies from the enemy deck. Use their tools alongside removal, then build a late board with Medivh the Hallowed.":
        "以四十点生命开局，还带着敌方牌库的复制。配合解牌使用他们的工具，再用「神圣的麦迪文」铺出后期场面。",
    "Crack The Egg of Khelos and copy its stages to hatch large Taunts. Reborn and repeated Deathrattles keep the hatch going after removal.":
        "敲开凯罗斯之卵并复制其各阶段，孵出大型嘲讽。复生和反复的亡语让孵化在解牌之后仍能继续。",
    "Prepare Soothsayer early, then copy and rebuild a wall of Taunts. Repeated Deathrattles add healing and fresh six-cost bodies.":
        "尽早准备占卜师，然后复制并重建嘲讽之墙。反复的亡语带来治疗和新的六费随从。",
    "Strengthen your healing, then turn it into damage with Ruby Sanctum. Welcome Home! reopens the location for another burst.":
        "强化你的治疗，再用红玉圣所把治疗转化为伤害。「欢迎回家！」重新打开地点，再来一波爆发。",
    "Buff Wilted Shadow in hand and turn its Health into Attack. Healing the enemy hero then forces repeated attacks into that hero.":
        "强化手牌的「凋零暗影」，把它的生命转化为攻击。给敌方英雄治疗反而迫使其反复承受攻击。",
    "Discount a doubled Alexstrasza, Guardian of Life turn. Heal back to full Health to turn the paired Battlecries into finishing damage.":
        "减费一个翻倍的「生命守护者阿莱克丝塔萨」回合。奶满生命，把成对战吼化为终结伤害。",
    "Pay exactly two mana for cards to grow Lotus Troublemaker's damage. Discounted eight-cost minions give the deck a second payoff.":
        "为卡牌支付恰好两点法力来养大「莲花惹事精」的伤害。被减费的八费随从给卡组带来第二重收益。",
    "Protect cheap attackers with Stealth, then buff their attacks. Spell Damage and Chrono Daggers provide reach after the first push.":
        "用潜行保护低费打手，再强化它们的攻击。法伤和时空匕首在第一波之后提供收割。",
    "Let friendly Disguised Operator copies die, then repeat their forced draws. An empty enemy deck turns the final chain into fatigue.":
        "让友方的「伪装特工」复制体死去，再重复它们的强制抽牌。空掉的敌方牌库把最后的链条化为疲劳。",
    "Shuffle cards to complete Lie in Wait, then build recurring Ninja pressure. Stealth attacks help draw and discount your next wave.":
        "洗入卡牌来完成「静候其变」，再建立反复的忍者压制。潜行攻击帮助抽牌并减费你的下一波。",
    "Discount a hand of burst spells, then replay the turn with Slice and Dice. Spell Damage makes each repeated knife more dangerous.":
        "减费一手爆发法术，再用「斩切」重放这个回合。法伤让每一把反复的飞刀更加致命。",
    "Imbue for a stream of discounted minions from other classes. Replay useful Battlecries and keep rebuilding until attacks can finish.":
        "灌注以获得源源不断、来自其他职业的减费随从。重放有用的战吼，不断重建，直到攻击能收尾。",
    "Craft custom locations with Elise the Navigator and replay her for more. Flexible resources and large late threats wear down answers.":
        "用领航员伊莉斯打造自定义地点，并再次打出她以获得更多。灵活的资源与大型后期威胁耗尽对方的解牌。",
    "Hold a Dark Gift minion to strengthen Cindersword. Weapon swings and efficient Combo turns keep your board pushing damage.":
        "留住一个暗影赠礼随从来强化「余烬之刃」。武器挥砍和高效的连击回合让你的场面持续输出。",
    "Build Herald upgrades while trading behind Taunts. A growing Windfury weapon or an improved Deathwing, Worldbreaker closes the game.":
        "在嘲讽背后交换的同时积累信使升级。不断成长的风怒武器，或强化过的「世界破坏者死亡之翼」，终结比赛。",
    "Turn Nature damage into buffs for Flux Revenant. Use the board lead to reach repeated weapon attacks and Herald threats.":
        "把自然伤害转化为「涌动亡魂」的增益。利用场面优势打出反复的武器攻击和信使威胁。",
    "Play six distinct minion types to finish Spirit of the Mountain. Use the reward and a possible Charge attack to turn boards into damage.":
        "打出六种不同的随从类型来完成「山岭之灵」。用奖励和可能的冲锋攻击把场面化为伤害。",
    "Grow Wailing Vapor with cheap Elementals, then burn through blockers. Boosted Fire spells and repeated Deathrattles provide the finish.":
        "用低费元素养大「哀嚎蒸汽」，再烧穿挡路者。强化的火焰法术和反复的亡语提供终结。",
    "Split Agamaggan into cheaper copies, then charge cards to the enemy's Health. Careful hand discounts let the burst continue.":
        "把阿伽玛甘分裂成更便宜的复制体，再把卡牌冲锋到敌方生命上。谨慎的手牌减费让爆发持续。",
    "Copy Earthen Drake across your board with Bat Mask. Discounts and Chrono-Lord Deios turn the end of your turn into a damage burst.":
        "用蝙蝠面具把「土灵幼龙」复制到你的整个场面。减费和时光领主迪欧斯把回合结束变成一波伤害。",
    "Seed Shreds of Time, then spend them on large Lifesteal and Rush Dragons. Efficient boards and buffs keep your attacks coming.":
        "埋下「时光碎片」，再把它们花在大型的吸血和突袭龙上。高效的场面和增益让你的进攻源源不断。",
    "Crack The Egg of Khelos while gaining armor and drawing. Extra copies of Endbringer Umbra repeat the hatch into more giant Taunts.":
        "在叠甲和抽牌的同时敲开凯罗斯之卵。末日使者安布拉的额外复制反复孵化出更多巨型嘲讽。",
    "Collect Blood Fighters and trade into a chain of larger summons. Each Deathrattle pulls the next threat straight from your hand.":
        "收集「鲜血斗士」，通过交换滚起一条更大的召唤链。每个亡语都从你手中直接拉出下一个威胁。",
    "Damage Time-Twisted Seer to strengthen your burn spells. Cycle through cheap cards, then turn armor and removal into a burst finish.":
        "伤害「时光扭曲先知」来强化你的直伤法术。快速过牌，再把护甲和解牌化为爆发收尾。",
    "Recruit large minions with Gladiatorial Combat. Copy and revive The Great Dracorex to clear enemy boards and keep attacking.":
        "用「角斗搏击」招募大型随从。复制并复活「巨兽德拉科雷克斯」清空敌方场面，持续进攻。",
}

# 卡组名 / 配方名（作者原创，deck/recipe 的 name 字段）
DECK_NAME_ZH = {
    "Pure Aura Paladin": "纯光环圣骑士",
    "Zee Shaman": "泽萨满",
    "Dragon Warrior": "龙战士",
    "Egg Death Knight": "蛋死骑",
    "Herald Death Knight": "信使死亡骑士",
    "Deathrattle Herald Demon Hunter": "亡语信使恶魔猎手",
    "Void Demon Hunter": "虚空恶魔猎手",
    "Attack Druid": "攻击德鲁伊",
    "Merithra Druid": "梅莉瑟拉德鲁伊",
    "Dragon Hunter": "龙猎",
    "Tripwire Hunter": "绊索猎",
    "Burn Mage": "直伤法师",
    "Manastorm Mage": "法力风暴法师",
    "Infinity Paladin": "无限圣骑士",
    "Equilibrium Quest Priest": "均衡任务牧师",
    "Medivh Imbue Priest": "麦迪文灌注牧师",
    "Aya Coin Rogue": "阿雅硬币盗贼",
    "Sneaky Herald Rogue": "潜行信使盗贼",
    "Mug Shaman": "大杯萨满",
    "Zee Herald Shaman": "泽信使萨满",
    "Egg Warlock": "蛋术士",
    "Herald Warlock": "信使术士",
    "Timethief Rafaam": "盗时者拉法姆",
    "Cannon Pirate Warrior": "大炮海盗战",
    "Drake Warlock": "幼龙术士",
    "Unholy Death Knight": "邪派死亡骑士",
    "Void Soul Demon Hunter": "虚空之魂恶魔猎手",
    "Chef Druid": "厨师德鲁伊",
    "Token Druid": "铺场德鲁伊",
    "Companion Hunter": "伙伴猎",
    "Elemental Mage": "元素法",
    "Two-Bit Rogue": "两费盗贼",
    "Raptor Corpse Aggro": "迅猛龙尸体快攻",
    "Bwonsamdi Deathrattle DK": "邦桑迪亡语死骑",
    "Thal'ena Corpse Value DK": "萨莱娜尸体价值死骑",
    "Colossus Quest Demon Hunter": "巨像任务恶魔猎手",
    "Broxigar Raza Demon Hunter": "布洛克斯拉扎恶魔猎手",
    "Azshara Ramp Druid": "艾萨拉跳费德",
    "Tripwire Face Hunter": "绊索打脸猎",
    "Colossal Magmaw Hunter": "巨型玛格玛猎",
    "Food Chain Quest Hunter": "食物链任务猎",
    "Titanographer Imbue Mage": "泰坦测绘灌注法",
    "Leyline Spell Mage": "地脉法术法",
    "Forbidden Sequence Quest Mage": "禁忌序列任务法",
    "Khelos Egg Paladin": "凯罗斯之卵圣骑士",
    "Khelos Egg Priest": "凯罗斯之卵牧师",
    "Raith Reborn Priest": "复生雷思牧师",
    "Azalina Thief Priest": "阿扎琳娜偷牌牧师",
    "Fan of Knives Burn Rogue": "刀扇直伤盗贼",
    "Ysera Fatigue Rogue": "伊瑟拉疲劳盗贼",
    "Lie in Wait Quest Rogue": "静候其变任务盗贼",
    "Muradin Herald Shaman": "穆拉丁信使萨满",
    "Muradin Masochist Shaman": "穆拉丁自虐萨满",
    "Godfrey Overdraw Warlock": "戈弗雷超抽术士",
    "Agamaggan Pig Warlock": "阿伽玛甘猪术士",
    "Wallow Dark Gift Warlock": "暗影赠礼沃尔术士",
    "Khelos Egg Warrior": "凯罗斯之卵战士",
    "Blood Fighter Lo'Gosh Warrior": "鲜血斗士洛戈什战",
    "Survive Quest Warrior": "求生任务战",
    "Pure Paladin": "纯圣骑士",
    "Casino Mage": "赌场法",
    "Discover Quest Mage": "发现任务法",
    "Stegodon Herenn Death Knight": "剑龙赫伦死亡骑士",
    "Blood Control Death Knight": "鲜血控制死亡骑士",
    "Raza Demon Hunter": "拉扎恶魔猎手",
    "Spell Demon Hunter": "法术恶魔猎手",
    "Perennial Aggro Demon Hunter": "多年生快攻恶魔猎手",
    "Azshara Druid": "艾萨拉德鲁伊",
    "Imbue Druid": "灌注德鲁伊",
    "Food Chain Quest Hunter": "食物链任务猎",
    "Magmaw Dinomancy Hunter": "玛格玛恐龙术猎",
    "Magma Hound Hunter": "岩浆猎犬猎",
    "Deios M.O.T.H.E.R. Hunter": "迪欧斯母亲猎",
    "Leyline Mage": "地脉法",
    "Imbue Mage": "灌注法",
    "Maiev Aggro Paladin": "玛维快攻圣骑士",
    "Mill Paladin": "疲劳圣骑士",
    "Captured Archmage Paladin": "被俘大法师圣骑士",
    "Quest Murloc Paladin": "鱼人任务圣骑士",
    "Dude Paladin": "新兵圣骑士",
    "Imbue Paladin": "灌注圣骑士",
    "Azalina Thief Priest": "阿扎琳娜偷牌牧师",
    "Khelos Egg Priest": "凯罗斯之卵牧师",
    "Prepare Soothsayer Priest": "准备占卜师牧师",
    "Ruby Sanctum Priest": "红玉圣所牧师",
    "Wilted Shadow OTK Priest": "凋零暗影 OTK 牧师",
    "Alexstrasza OTK Priest": "阿莱克丝塔萨 OTK 牧师",
    "Stealth Burn Rogue": "潜行直伤盗贼",
    "Ysera Fatigue Rogue": "伊瑟拉疲劳盗贼",
    "Lie in Wait Quest Rogue": "静候其变任务盗贼",
    "Slice and Dice OTK Rogue": "斩切 OTK 盗贼",
    "Imbue Rogue": "灌注盗贼",
    "Elise Rogue": "伊莉斯盗贼",
    "Dark Gift Rogue": "暗影赠礼盗贼",
    "Herald Shaman": "信使萨满",
    "Masochist Shaman": "自虐萨满",
    "Quest Shaman": "任务萨满",
    "Elemental Aggro Shaman": "元素快攻萨满",
    "Agamaggan Warlock": "阿伽玛甘术士",
    "Drake Warlock": "幼龙术士",
    "Dragon Shreds Warlock": "龙之碎片术士",
    "Khelos Egg Warrior": "凯罗斯之卵战士",
    "Lo'Gosh Warrior": "洛戈什战士",
    "Spell Damage Burn Warrior": "法伤直伤战",
    "Gladiator Recruit Warrior": "角斗招募战",
}
