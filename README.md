# SoloStone 简体中文汉化补丁（适配 0.6.0）

给 [SoloStone](https://github.com/KeyStarr/SoloStone)（《炉石传说》离线单机 Mod）做的**完整简体中文汉化**。

> **本仓库**：<https://github.com/MyMasterYi/SoloStone-zh-CN>  
> **上游项目**：<https://github.com/KeyStarr/SoloStone>  
> **成品下载**：进入仓库 [Releases](https://github.com/MyMasterYi/SoloStone-zh-CN/releases) 页面，下载最新版 `SoloStone-0.6.0-zh-CN-v1.1.zip`（[直链](https://github.com/MyMasterYi/SoloStone-zh-CN/releases/download/v1.1/SoloStone-0.6.0-zh-CN-v1.1.zip)），解压后双击 `一键汉化.bat` 即可。v1.1 在 v1.0 基础上补译了金色卡牌解锁页、存档删除弹窗、自绘卡组编辑器等 274 处漏译。

- **适配版本**：SoloStone **Alpha 0.6.0**（release `234b8809`）/ 炉石客户端 **37.2.0.258741**
- **原版 0.6.0 下载**（先装原版再打补丁）：[Windows 安装器 `SoloStone-Setup-0.6.0.exe`](https://github.com/KeyStarr/SoloStone/releases/download/v0.6.0/SoloStone-Setup-0.6.0.exe) · [免安装 zip `SoloStone-0.6.0.zip`](https://github.com/KeyStarr/SoloStone/releases/download/v0.6.0/SoloStone-0.6.0.zip) · [官方 v0.6.0 Release 页](https://github.com/KeyStarr/SoloStone/releases/tag/v0.6.0)
- **新增模式的汉化**：经典模式（Classic）的 25 个商品、12 套配方、36 套 NPC 经典卡组，以及牌局追踪器、卡组统计、UI 模式 / 触控操作等新界面

## 快速开始（推荐）

**补丁不用解压到游戏目录。** 把发布包 zip 解压到任意位置（桌面、下载文件夹都行），或直接下载仓库里的 `0.6 汉化版/` 文件夹，然后：

1. **退出游戏**（SoloStone 启动器和炉石客户端都要关掉）。
2. 双击解压目录里的 **`一键汉化.bat`**（仓库里对应 `0.6 汉化版\一键汉化.bat`），直接回车选 **1 安装**（选 2 可还原原版）。脚本会：
   - 读取 `%LOCALAPPDATA%\SoloStone\install.json` 的 `clientPath`，**自动定位游戏安装目录**；
   - 备份游戏目录里现有的 DLL 为 `*.bak.<时间戳>`；
   - 把两个中文 DLL 复制到 `<clientPath>\BepInEx\plugins\`；
   - 同步启动器校验哈希（共 4 处字段），避免 `File check failed`。
3. 启动 SoloStone，界面即为中文。

> 也就是说：**补丁本身放在哪都行，安装脚本负责把它装进游戏目录。** 不需要、也不应该把补丁文件直接解压到游戏目录里。
>
> 如果同时使用**炉石传说盒子（网易）**，可选运行 `炉石传说盒子适配\一键适配工具.bat`（发布包 zip 里也附带），回车选 1 让启动器接受被改写的 `client.config`；不用的话可完全忽略。该脚本选 2 可还原原版配置。注意仅适用于网易盒子，HDT / Firestone 会把配置整体覆盖成残缺文件、不适用。
>
> 想临时回到官方英文版：双击同一个 `一键汉化.bat` 选 **2**。它会从启动器 payload 取回官方原版 DLL（校验 SHA-256），把当前中文 DLL 备份为 `*.bak.zh.<时间戳>` 后同步哈希；要装回中文再双击选 1。

> 如果要手动操作：把仓库根目录的 `SoloStone.Plugin.dll`、`SabberStoneCore.dll` 一起复制到  
> `<clientPath>\BepInEx\plugins\`（`clientPath` 见 `%LOCALAPPDATA%\SoloStone\install.json`），  
> 然后运行 `zh_CN_translation\sync_hash.bat` 同步哈希。**不同步哈希会报 `File check failed`。**
>
> ⚠️ **两个 DLL 必须成对替换**：`SabberStoneCore.dll` 里装的是中文卡牌库，只换界面 DLL 的话，  
> 牌局追踪器、卡组统计里的卡牌名仍是英文。
>
> 卡组名说明：卡组名是**购买/借用那一刻写进存档**的快照。旧存档里在英文版时期买过的卡组会保持英文名  
> （例如 `Raza Demon Hunter`），重新买一次或用新存档即可看到中文名；不需要为了汉化专门开新存档。

## 汉化范围

- **界面文字**（C# 硬编码字符串）：存档管理、商店、合成、成就系统（64 个成就）、欢迎/帮助弹窗、游戏菜单、借用套牌、难度与节奏选择、语言设置等，共 **2225 处 / 146 个方法**
- **数据文件**（编译进 DLL 的嵌入资源）：NPC 性格、60 个人物简介、商店 392 个商品描述、59 套卡组名、84 套配方名与卡组名、36 套经典 NPC 卡组名
- **0.6.0 新增界面**：经典模式提示、牌局追踪器（牌库/手牌/奥秘/计数标记/起手换牌指南）、卡组统计、UI 模式、触控操作及相关设置说明
- **卡牌库**（`SabberStoneCore.dll` 内置的 facts）：**8333 张主表 + 2389 张 overlay 全部套用官方简中译名**（官方库有中文名的覆盖 99.9% / 100%），  
  牌局追踪器、卡组统计、卡组预览里的卡名都跟着变中文；除 `name` 外所有字段零改动，卡牌效果与规则完全不变
- **术语校准**：163 处专有名词 / 关键词按炉石官方简体中文译名重译（Herald→兆示、Raza→拉兹、Merithra→麦琳瑟拉、M.O.T.H.E.R.→纯净圣母、Leyline→魔网、Lie in Wait→暗中设伏、Slice and Dice→随缘刀法等），另有 **84 套配方的玩法说明（preview 与 guide 的 strategy/mulligan 共 156 段）**&#x6574;段重译，详见 [`zh_CN_translation/README.md`](zh_CN_translation/README.md)

完整说明见 [`zh_CN_translation/README.md`](zh_CN_translation/README.md)。

## 这一版是怎么做的

本补丁采用**程序集级补丁**制作，直接以官方原版 DLL 为基底精确汉化：

1. 以 **官方 0.6.0 原版 DLL 为基底；**
2. **按「类型 + 方法 + 下标 + 原文校验」精确替换 2225 处界面字符**串（146 个方法）；
3. 0.6.0 新增 / 改写文案用同一套规则单独维护；
4. 替换 6 个已汉化的嵌入数据资源；
5. 另起一路对 `SabberStoneCore.dll` 做资源替换：facts 卡牌库整体换成中文卡名版。

好处是**不需要重新编译、不需要游戏引用库**，除字符串与数据外，程序集与官方版逐字节等价。  
已用 Mono.Cecil 严格校验：

- Plugin：2485 个类型、15508 个方法、13183 个字段、32 个资源、18 个程序集引用、11 条程序集特性**完全一致**；
- Core：4395 个类型、17203 个方法、563924 条 IL 指令、749 个异常处理块、24463 个局部变量、4 个资源**完全一致**。

> 精确替换很重要：`Career` / `Collection` / `Diamond` 这类词在 0.6 里同时用于成就判定逻辑，  
> 若按字符串值全局替换会误伤逻辑；本补丁只改需要汉化的那些位置。
>
> 有三类刻意保留英文：`LocalCoreProgression.ClassName`（被 `HeroClass()` 的 `Enum.Parse` 当键用，译了会导致经典卡组创建失败）；  
> `Won` / `Tied` / `Abandoned` / `Standard` / `Classic` 等**比较键**（界面上玩家看到的那份文案是另一处字符串，已译）；  
> 以及借用套牌名前缀 `Loaner: `——它在 `ExpectedHeader` / `CraftingRecipe` 生成、在 `ValidateNative` 读回校验，  
> 是一组**跨方法配对键**，三处必须字面一致。只改生成端会让原生 UI 校验失败，导致进不了游戏。

## 目录结构

```
SoloStone-zh-CN/
├── README.md                          本说明
├── LICENSE / NOTICE / LICENSE-ADDITIONAL-PERMISSION.md
│                                      上游 AGPL-3.0 许可证与归属声明
├── SoloStone.Plugin.dll               0.6.0 中文版成品：界面（构建输出，直接替换用）
├── SabberStoneCore.dll                0.6.0 中文版成品：卡牌库（必须一起替换）
├── 0.6 汉化版/                         自包含成品目录：两个 DLL + 一键汉化脚本（下载到任意位置即可运行）
├── 炉石传说盒子适配/                   可选：网易炉石盒子的 client.config 适配脚本（默认不运行）
├── 发布包/                             Release 用 zip + 发布说明
├── zh_CN_translation/                 汉化工具链（源码核心）
│   ├── README.md                      汉化补丁详细说明
│   ├── rebuild.py                     从官方 DLL 重新生成两个中文 DLL
│   ├── patch_spec.json                程序集补丁规格（方法级精确替换表）
│   ├── patch_tool/                    Mono.Cecil 补丁工具（C#，含 dump/patch/verify/il/res/classzh）
│   ├── tools/                         快照、打包发布、facts 中文库生成等脚本
│   ├── data_060/                      0.6.0 已汉化的数据文件 + facts 中文库
│   ├── en2zh_names.json / ui_mapping_060.json
│   │                                  官方卡名对照表 / UI 映射（校准译名用）
│   └── zh_060.py / zh_ui_round*.py / translate*.py
│                                      历轮补译脚本（作为翻译记忆保留）
├── upstream/                          上游 KeyStarr/SoloStone 的 clone（参考用，不纳入本仓库）
└── 版本归档/                          本地回滚备份与截图（不纳入 git）
```

## 自己重新生成 / 改译文

```bash
# 需要 .NET SDK 10 + Python 3；用官方 0.6.0 DLL 重建（会校验 SHA-256）
python zh_CN_translation/rebuild.py --official <官方原版 SoloStone.Plugin.dll 路径>
```

改译文：编辑 `zh_060.py`（0.6 新增文案）或 `ui_mapping_060.json`（完整映射），  
再按 [`zh_CN_translation/README.md`](zh_CN_translation/README.md) 的说明重新生成 `patch_spec.json` 并重建。

## 免责声明

- 本汉化基于 SoloStone Alpha 0.6.0，**仅修改显示文本与数据文件中的文本**，不改变游戏逻辑、卡牌规则或存档格式。
- 由于 SoloStone 启动器会校验插件哈希，替换 DLL 后必须同步哈希；本仓库脚本已自动处理。
- SoloStone 是免费粉丝项目，与暴雪无关；本汉化补丁同样是非官方、非盈利的个人工作。
- 配方卡组名多为 SoloStone 作者自创的构筑原型，并不都是官方卡组；命名的专有名词与关键词已按炉石官方简体中文译名校准。
