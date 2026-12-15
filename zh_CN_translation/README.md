# SoloStone 简体中文汉化补丁 · 0.6.0 适配说明

基于 SoloStone **Alpha 0.6.0**（release `234b8809`，炉石客户端 37.2.0.258741）制作的**源码级完整汉化**。

> 本目录是汉化补丁的工作区，包含译文、数据文件、补丁规格、构建工具与说明。  
> 最终产物是仓库根目录的**两个已编译中文文件**：`SoloStone.Plugin.dll`（界面）与 `SabberStoneCore.dll`（卡牌库），
> 一起替换到游戏目录即可生效。



---

## 一、这是什么

一套完整的中文汉化，覆盖 SoloStone 作者原创的、会显示给玩家的全部英文文本，并把暴雪的游戏内容名称替换为《炉石传说》官方简体中文译名。

SoloStone 的界面文字大量硬编码在 C# 源码里，数据文件在编译时被嵌入进插件 DLL（`GetManifestResourceStream` 读取），磁盘上没有独立文件。  
本补丁采用**程序集级补丁**方式制作，不需要改源码或重新编译：

| 步骤    | 做法                                                                                            |
| ----- | --------------------------------------------------------------------------------------------- |
| 基底    | 官方 0.6.0 原版 `SoloStone.Plugin.dll`（SHA-256 `2225A89C…`）                                         |
| 译文替换 | 用 Mono.Cecil 按「类型 + 方法 + 下标 + 原文校验」生成**方法级精确替换表**（2225 处 / 146 个方法） |
| 新文案   | 0.6 新增/改写的可见文本按「类型 + 方法 + 下标 + 原文校验」写入                                                       |
| 数据    | 6 个嵌入 JSON 资源整体替换为已汉化版本（650 条数据译文）                                          |
| 卡牌库   | 另起一路替换 `SabberStoneCore.dll` 里的 facts 资源，8333 主表 + 2389 overlay 全部套用官方简中                          |
| 校验    | 用 Cecil 逐项比对补丁前后的 IL / 元数据，确保除字符串与资源外完全一致                                                     |

**为什么必须精确替换**：`Career`、`Collection`、`Diamond`、`Golden`、`Ranked` 等短词在 0.6 里既用于界面标签，  
也用于成就判定等逻辑比较。按字符串值全局替换会误伤逻辑。方法级替换表只改动需要汉化的位置，  
校验结果显示**涉及成就/存档判定逻辑的方法改动为 0**（4 个名字像逻辑的方法，改的都是面向玩家的错误提示句）。

**卡牌文本不需要翻译**：SoloStone 内置炉石官方简体中文卡牌文本（`facts/violet-hold-2026-09.zhCN.json`）。
但**卡牌名**是从 facts 主表的 `name` 字段读的（`Cards.FromId(id).Name`），所以追踪器、卡组统计会显示英文；
这一版直接把 facts 主表的 8333 个 `name` 换成中文（详见「三」）。


---

## 二、汉化内容与规模

针对 SoloStone Alpha 0.6.0 的完整汉化覆盖以下数据与界面内容：

| 类别                   | 规模      | 译文处理                                                |
| -------------------- | ------- | --------------------------------------------------- |
| 商店商品描述               | 392 条    | 全量译文（含 12 套经典配方说明）                                 |
| 配方（name / archetype） | 84 套     | 全量译文                                                |
| NPC 卡组名              | 59 套     | 全量译文                                                |
| 经典 NPC 卡组名           | 36 套     | 新增翻译（见 `zh_060.py`）                               |
| NPC 性格 / 人物简介        | 10 / 60 | 全量译文                                                |
| 硬编码 UI 字符串           | 615 条中文 | 2225 处方法级精确替换（146 个方法）                            |
| 嵌入资源                 | 32 个     | 含 `classic-decks-v1.json`、`classic-bindings.txt` |

新增文案的译法集中在 `zh_060.py`，包括：

- 经典 12 套配方（控制战士、中速萨满、奇迹潜行者、咆哮德鲁伊、动物园术士、冰霜法师、手牌术士、陷阱猎人…）
- 牌局追踪器全部选项说明（牌库追踪、手牌标记、奥秘助手、计数标记、起手换牌指南、卡牌原画/历史等）
- 卡组统计、UI 模式、触控操作、经典模式的提示与错误弹窗

翻译口径：卡名用「」标注并采用官方简体中文译名，卡组名采用社区通俗简称，  
"Off by default. Also in Options > …" 统一译为「默认关闭。也可在「选项 > …」中设置。」

---

## 三、中文卡牌库（`SabberStoneCore.dll`）与术语校准

### 1. 卡牌名

牌局追踪器、卡组统计里的卡名来自 `Cards.FromId(id).Name`，读的是 `SabberStoneCore.dll` 里嵌入的
`SabberStoneCore.Resources.Facts.violet-hold-2026-09.json`（8333 条主表 + 2389 条 overlay），
跟客户端语言无关——这就是「卡牌预览是中文、追踪器却是英文」的原因。

`tools/gen_facts_zh.py` 把主表 `name` 全部换成官方简中译名：

| 项 | 结果 |
| --- | --- |
| 主表 | 8325 / 8333（**99.9%**） |
| overlay | 2389 / 2389（**100%**） |
| 未匹配 | 8 条（`FB_LKDebug001/002`、`TB_BaconShop_HP_015e/048e`、`TOT_067e/111e/112e/332e` —— 官方库里也没有中文名的调试/附魔卡） |

译名来源：HearthstoneJSON 官方 `zhCN/cards.json`（36803 张），并用官方 `enUS/cards.json` 建了
`en2zh_names.json`（25456 条「英文名 → 中文名」对照）来兜住 `WE1_` 这类别名 id。
**除 `name` 外所有字段零改动**，卡牌效果、费用、身材、规则完全不变，`verify` 输出 IL/元数据完全一致。

### 2. 术语校准（163 处）

早期译文有若干凭音直译、或用词不统一的地方。`tools/fix_terms.py` 按官方译名统一修正
`recipes-v1.json` / `catalog-v1.json` / `decks-v1.json` 里的卡组名、商品描述和配方简称：

| 原文 | 改为 | 依据 |
| --- | --- | --- |
| 信使（Herald） | **兆示** | 大地的裂变关键词，官方「兆示」 |
| 拉扎 / 梅莉瑟拉 / 阿雅 / 伊莉丝 / 阿扎琳娜 / 阿伽玛甘 | 拉兹 / 麦琳瑟拉 / 艾雅 / 伊莉斯 / 阿扎莉娜 / 阿迦玛甘 | 官方卡名 |
| 迪欧斯 / 凯罗斯 / 赫伦 / 戈弗雷 / 布洛克斯 / 沃尔 / 雷思 | 戴欧斯 / 凯洛斯 / 赫雷恩 / 高弗雷 / 布洛克斯加 / 瓦洛 / 瑞亚丝塔萨 | 官方卡名 |
| 玛格玛（Magmaw） | **熔喉** | 官方卡名 |
| 地脉 / 灵脉（Leyline） | **魔网** | 官方关键词 |
| 静候其变 / 守株待兔（Lie in Wait） | **暗中设伏** | 官方卡名 |
| 斩切（Slice and Dice） | **随缘刀法** | 官方卡名 |
| 暗影赠礼 / 暗影赐福（Dark Gift） | **黑暗之赐** | 官方关键词 |
| 凋零暗影 / 枯萎暗影（Wilted Shadow） | **枯萎之影** | 官方卡名 |
| 多年生（Perennial） | **累世** | 官方卡名（累世巨蛇） |
| 邪派（Unholy） | **邪恶** | 死亡骑士符文「邪恶」 |
| 占卜师（Soothsayer） | **预言师** | 官方卡名 |
| 绊线（Tripwire） | **绊索** | 官方卡名 |
| 红玉圣所（Ruby Sanctum） | **红玉圣殿** | 官方卡名 |
| 大杯萨满（Mug） | **穆格·兹伊萨满** | `Mug'Zee` 是角色名，不是「大杯」 |
| 泽 / 泽信使 | **兹伊 / 兹伊兆示** | `Mug'Zee` |
| 凯罗斯之卵 | **凯洛斯的蛋** | 官方卡名「凯洛斯的蛋」 |
| 比格尔斯沃斯 | **比格沃斯** | 官方卡名 |
| 时光领主迪欧斯 | **时空领主戴欧斯** | 官方卡名 |

同时把卡组名补全为职业全名（`龙猎` → `龙猎人`、`蛋死骑` → `蛋死亡骑士`、`法伤直伤战` → `法伤直伤战士`），
职业简称只保留在 `archetype` 列。脚本自带 `--dry-run`，每条命中都会打印「旧值 → 新值 + 依据」。

---

## 四、成品用法（推荐）

1. **退出游戏**（SoloStone 启动器和炉石客户端都要关掉）。
2. 双击 `一键汉化.bat`，直接回车选 **1 安装**。它会：
   - 从 `%LOCALAPPDATA%\SoloStone\install.json` 的 `clientPath` 定位插件 DLL；
   - 把现有 DLL 备份为 `*.bak.<时间戳>`；
   - 复制仓库根目录的 `SoloStone.Plugin.dll` 与 `SabberStoneCore.dll` 过去；
   - 调用 `sync_hash.ps1` 同步哈希，并**回读 install.json 校验哈希确已生效**。
3. 启动 SoloStone 验证。

也可以只同步哈希（例如手动替换了 DLL）：双击 `sync_hash.bat`，或

```powershell
.\sync_hash.ps1 -DryRun      # 只计算显示
.\sync_hash.ps1 -DllPath "D:\路径\SoloStone.Plugin.dll"
```

> ⚠️ **两个 DLL 必须成对替换**：只换界面 DLL 的话，追踪器 / 卡组统计里的卡名仍是英文（卡名在 `SabberStoneCore.dll` 里）。

> 卡组名说明：卡组名是**购买 / 借用那一刻写进存档**的快照。旧存档里在英文版时期买过的卡组会保持英文名
> （例如 `Raza Demon Hunter`、`Void Demon Hunter`），重新买一次或用新存档即可看到中文名；
> **不需要为了汉化专门开新存档**，其余界面文案都是实时读 DLL 的。

> 需要还原官方原版：双击 `一键汉化.bat` 选 **2**（或 `sync_hash.bat` 选 2）。脚本从启动器 payload
> 取回官方 0.6.0 DLL（校验 SHA-256），先把当前中文 DLL 备份为 `.bak.zh.<时间戳>`，再复制原版并同步哈希；
> 装回中文双击选 1。手动回滚仍可把 `.bak.<时间戳>` 复制回去，再运行 `sync_hash.bat`。

---

## 五、从源码重新生成

需要 **.NET SDK 10**（工具用 net10.0 + Mono.Cecil 0.11.6）、**Python 3**，以及**官方 0.6.0 原版的两个 DLL**。

```bash
python rebuild.py --official <官方原版 SoloStone.Plugin.dll> \
                  --official-core <官方原版 SabberStoneCore.dll>
```

`rebuild.py` 会：

1. 校验官方 DLL 的 SHA-256（必须是 `2225A89C…` / `ED669FC8…`；`patch_spec.json` 的方法下标依赖这个版本）；
2. 编译 `patch_tool/`；
3. 按 `patch_spec.json` + `data_060/` 生成中文 `SoloStone.Plugin.dll`；
4. 重写 `DeckStatsText.ClassName` 的方法体（11 个中文职业名，纯字符串改不动这段）；
5. 用 `res` 把 `data_060/facts/facts_zh.json` 换进 `SabberStoneCore.dll`；
6. 对两个文件各跑一次 `verify`，输出 `VERIFY PASS`。

输出默认覆盖仓库根目录的两个 DLL，可用 `--out` / `--out-core` 指定别处，`--skip-core` 只做界面。  
若本机已装过中文 DLL，游戏目录里的就不是原版了——用 `.bak` 备份或重新下载官方 0.6.0 安装包取得原版。

`patch_tool` 十个子命令：

```bash
dotnet <tool.dll> dump    <dll> <out.json> [resourceDir]              # 导出方法/字符串/资源
dotnet <tool.dll> patch   <official> <out> <spec> <dataDir> [refDir…] # 打补丁（字符串 + 6 个数据资源）
dotnet <tool.dll> verify  <official> <patched> [--skip-il]            # 完整性校验
dotnet <tool.dll> il      <dll> <typeFullName> <methodName> [overloadIdx] # 看单个方法体的 IL
dotnet <tool.dll> ilmi    <dll> <methodIndex>                         # 按下标反汇编（与 dump 编号一致）
dotnet <tool.dll> xref    <dll> <方法名子串>                           # 查调用方（显示文案安全性审计）
dotnet <tool.dll> res     <dll> <out> <resourceName> <file> [refDir…] # 只换一个嵌入资源
dotnet <tool.dll> classzh <dll> <out> [refDir…]                       # 重写 DeckStatsText.ClassName
dotnet <tool.dll> zhcap   <dll> <out> [refDir…]                       # 重写 RecipeLibrary.Capital 难度/风格 token
dotnet <tool.dll> zhret   <dll> <out> <spec.json> [refDir…]           # 在指定方法 ret 前插入显示文本替换
```

`patch` 需要能解析 `Assembly-CSharp` 等游戏程序集，默认会从 `install.json` 的 `clientPath` 推导  
`Hearthstone_Data\Managed` 与 `BepInEx\core`，也可用 `[refDir…]` 手动补充。

> `classzh` 有个坑：构造 `string.op_Equality` 时如果用 `ImportReference` 会**新增一条程序集引用**（18 → 19），
> `verify` 会报不一致。正确做法是用 `module.TypeSystem.String` 手工构造 `MethodReference`。
> 另外 Cecil 不能就地写同一个文件，必须先写临时文件再 `os.replace`。

---

## 六、改译文 / 维护新版本

**改 0.6 新增文案**（经典商品/配方/卡组名、追踪器 UI 等）：编辑 `zh_060.py`，然后

```bash
python tools/gen_spec.py     # 重新生成 patch_spec.json 的全局替换表
python tools/apply_zh.py     # 更新数据译文（需要先有 data060_zh/ 工作目录）
python rebuild.py --official <官方 0.6.0 DLL>
```

**改已有译文**：`ui_mapping_060.json` 是全部 499 条「英文 → 中文」的可读映射表，  
用它查到英文原串，再直接编辑 `patch_spec.json` 的 `methodReplacements` 中对应中文值，然后  
`python rebuild.py --official <官方 0.6.0 DLL>`。

**改第二轮补译**：编辑 `zh_ui_round2.py` 里对应条目（`ROUND2` 元组含原文校验，`STARTER_DECKS` / `CLASSIC_STARTER` 按原串匹配），再

```bash
python tools/apply_ui_round2.py --dump <官方 0.6.0 DLL 的 dump.json>
python rebuild.py --official <官方 0.6.0 DLL>
```

dump.json 用 `dotnet patch_tool/bin/Debug/net10.0/patch_tool.dll dump <官方.dll> en060.json <资源目录>` 生成。

**改第三轮补译**：编辑 `zh_ui_round3.py`，再

```bash
python tools/apply_ui_round3.py --dump <官方 0.6.0 DLL 的 dump.json>
python rebuild.py --official <官方 DLL> --official-core <官方 Core>
```

**改数据文案**：直接编辑 `data_060/` 下对应 JSON，然后重建。

**改卡组名 / 术语**：编辑 `tools/fix_terms.py` 的 `TERMS` 与 `NAME_OVERRIDE`，先 `--dry-run` 看命中，
再去掉参数正式写入。注意脚本会重写整个 JSON（`indent=1`、`ensure_ascii=False`），与原始格式一致。

**改卡牌名**：改 `tools/gen_facts_zh.py` 的 `MANUAL`，重新生成 `data_060/facts/facts_zh.json` 后再重建 Core。
不要手改 `facts_zh.json`——它 2.2 MB，手工改容易错位。

**适配更新的上游版本**：`patch_spec.json` 的方法下标会失效，必须重跑对齐流程：  
dump 新官方 DLL → 按方法级替换表生成 spec 与数据译文 → `verify`。  
`tools/` 里的生成脚本就是本次适配的流程记录，所需输入（dump JSON、上游 git 仓库、环境变量）  
见 [`tools/README.md`](tools/README.md)。每次都建议检查 `verify` 输出与「改动位置清单」，  
确认没有替换到逻辑常量。

---

## 七、翻译原则与注意事项

1. **只翻 SoloStone 自创的硬编码字符串**；炉石客户端原生字符串（`NativeStrings.Get("GLOBAL_…")`）跟随客户端语言，不翻。
2. **日志、调试、异常消息不翻**（便于排查问题）；但面向玩家的完整错误提示句（如 `File check failed: …`）会翻。
3. **暴雪角色名、扩展包名、卡背名、卡牌名**采用炉石官方简体中文译名。
4. **NPC 的 BattleTag 式昵称**（如 "Dragonyyyy"）保留英文，它们是 ID 性质的对战昵称。
5. **绝不做通用词全局替换**：`Classes` / `Progression` / `Collection` / `Career` 等词既是界面标签又是代码/逻辑标识，  
   必须用方法级精确替换。这也是本版补丁规格的设计原因。
6. 拼接字符串片段（如 `' card in hand'`）保留原有前后空格，避免破坏拼接结果。

---

## 八、文件清单

```
zh_CN_translation/
├── README.md                     本说明
├── 一键汉化.bat / install_zh.ps1   一键部署（备份 + 替换 + 同步哈希，bat 带还原菜单）
├── sync_hash.bat / .ps1 / .py   哈希同步（Windows 双击/ PowerShell / Python 三种）
├── rebuild.py                    从官方 DLL 重建两个中文 DLL（含哈希校验与 verify）
├── data_060/                     0.6.0 已汉化的数据文件
│   ├── shop/{catalog-v1.json, recipes-v1.json}
│   ├── npc/{decks-v1.json, classic-decks-v1.json, personalities-v1.json, notables-v1.json}
│   └── facts/facts_zh.json       中文卡牌库（2.2 MB，换进 SabberStoneCore.dll）
├── en2zh_names.json              官方 enUS↔zhCN 卡名对照（25456 条，术语校准用）
├── zh_060.py                     0.6.0 新增文案的中文译文（可读、可改）
├── zh_ui_round2.py               第二轮补译（追踪器 / 卡组统计 / 商店分类……）
├── zh_ui_round3.py               第三轮补译（天梯结算 / 奖励界面 / 商店职业标签……）
├── ui_mapping_060.json           全部「英文 → 中文」UI 映射
├── patch_spec.json               程序集补丁规格（方法级精确替换表；当前 146 方法 / 2225 处）
├── patch_tool/                   Mono.Cecil 工具（dump/patch/verify/il/ilmi/xref/res/classzh/zhcap/zhret）
├── tools/                        适配与维护脚本（详见 tools/README.md）
│   ├── README.md                 生成脚本的调用顺序与注意事项
│   ├── align.py                  dump 序列对齐，生成迁移表
│   ├── gen_spec.py / apply_zh.py 生成 spec / 更新数据译文
│   ├── apply_ui_round2.py        合并第二轮补译
│   ├── apply_ui_round3.py        合并第三轮补译 + 硬编码卡名批量替换
│   ├── gen_facts_zh.py           生成中文卡牌库
│   ├── fix_terms.py              按官方译名校准卡组名 / 商品描述（163 处）
│   └── fix_recipe_names.py       早期版本的配方名修正（已被 fix_terms.py 覆盖）
├── data/                         译文记忆库（早期译文数据，不直接用于部署）
├── dict_zh.py                    暴雪内容官方中文译名词典
├── deck_desc_zh.py               卡组/配方玩法描述翻译
├── translate.py                  早期数据文件汉化脚本
├── translate_archetype.py        早期卡组名（archetype）汉化脚本
└── translate_achievements.py     早期成就系统汉化脚本
```

---

## 九、版本与已知边界

- **基于版本**：SoloStone Alpha 0.6.0 / 炉石客户端 37.2.0.258741。
- **官方 DLL SHA-256**：Plugin `2225A89C45C5D7882CF078F8B2E392F191504B3DB879A33EC9B21A1BE6ED4F0F`、
  SabberStoneCore `ED669FC870C377BBFFE740F727C02F2B3A42D5C88F565269A21980893F00B63C`。
- **中文 DLL SHA-256**（v1.1，在 v1.0 基础上补译金色卡牌解锁页、存档删除提示、存档删除弹窗、自绘卡组编辑器/导航/结算界面等 274 处）：Plugin `554FC1C4333C5E2A8FEE34C8614D6A4C46F1EB2BEB4A4EFA7F117BBE93A7620D`、
  SabberStoneCore `5AAEDC7DC48FBECFB77D5180ECC51C3017F910A84169A99E7FB6D158DA065A53`。
- 官方 DLL 更新后本补丁**不会自动适配**：启动器升级会覆盖插件，需等本仓库发布对应版本，或按「五」自行重建。
- `recipes-v1.json` 的 `preview`（84 套）与 `guide.strategy`/`guide.mulligan`（84×2 段）已全部汉化为官方术语；`catalog-v1.json` 的 `Description` 亦已汉化。
- `catalog-v1.json` 中 `CosmeticsSource` / `HubCosmeticsSource` / `PetsSource` 的内部注释与卡背内部名是元数据，不显示给玩家，保持英文。
- 经典系列 36 套 NPC 卡组名按直译 + 职业简称处理；配方卡组名沿用社区简称（`兆示DK`、`蛋牧`），
  但其中的专有名词与关键词已全部按官方译名校准。
- 刻意保留英文的几处：控制台/日志前缀（`UI_MODE`、`STATS_SCREEN`）、`LocalCollectionUI` 的自定义回退界面、
  `LocalCoreProgression.ClassName`（被 `HeroClass()` 的 `Enum.Parse` 当键用），以及 `Won`/`Tied`/`Abandoned`/`Standard`/`Classic` 等比较键。
- 段位名 `Bronze` / `Silver`、奖励类型 `EPIC` / `CardBack` / `Token`、`npc.n.*` 内部 id 与 NPC 的 BattleTag 昵称（PrinceGnome、GrumpyGnoll 等）也保持英文：它们是存档数据键 / ID 性质内容，没有独立显示映射，改了会影响判定。
- **借用套牌前缀 `Loaner: ` 也是比较键，勿译**：`NativeUIProbe.ExpectedHeader` / `CraftingRecipe` 用它**生成**原生套牌名，
  `NativeUIProbe.ValidateNative` 用同一个值读回**校验**。此前曾把前两处译成「借用套牌：」而漏了校验端，
  结果原生 UI 抛 `Native selected contents differ from projection` → `NATIVE_UI_BLOCKED` → 主菜单加载不完 →
  每次启动停在存档选择器（unclean-exit 死循环）。三处必须字面一致，已统一回英文。
  排查方法：`tools` 里对 dump 做「同一英文串多处出现、部分改部分未改」的审计，凡涉及**生成/校验配对**的短 token 一律不译。
- `SabberStoneCore.dll` 的 facts 里仍有 8 个卡名是英文（官方库里没有中文名的调试/附魔卡）。
- 汉化仅改显示文本与数据文件中的文本，不改变游戏逻辑、卡牌规则或存档格式。

