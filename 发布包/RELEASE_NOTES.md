# SoloStone 0.6.0 简体中文补丁 v1.1（补译稳定版）

适配 SoloStone Alpha 0.6.0（release `234b8809`）/ 炉石客户端 37.2.0.258741。基于程序集级补丁完成全量汉化，游戏逻辑、卡牌规则、存档格式均未改动；只替换显示文本与内置数据里的文本。

## 下载

下载下方附件 `SoloStone-0.6.0-zh-CN-v1.1.zip`（6 MB，自包含，无需 Python）。

> 本版本在 v1.0 首发版基础上补齐漏译（金色卡牌解锁页、存档删除弹窗、自绘卡组编辑器/导航/结算等 274 处），针对 SoloStone Alpha 0.6.0 完整适配。「第一次做盒子适配」的用户可直接覆盖安装。

## 补丁要放在哪？

**不用解压到游戏目录。** 补丁放在任意位置都行（桌面、下载文件夹都可以）。
安装脚本会自动读取 `%LOCALAPPDATA%\SoloStone\install.json` 的 `clientPath` 找到游戏目录，
把两个 DLL 复制进去并同步校验哈希。

## 安装

1. 退出 SoloStone 启动器和炉石客户端。
2. 解压后双击 `一键汉化.bat`，直接回车选 **1 安装**：自动定位游戏目录、备份现有 DLL、替换两个中文 DLL、同步校验哈希（4 处字段）。
3. 启动 SoloStone，界面即为中文。

> 也可以手动把两个 DLL 覆盖到 `<clientPath>\BepInEx\plugins\`（`clientPath` 见 `%LOCALAPPDATA%\SoloStone\install.json`），再运行 `sync_hash.ps1`。**不同步哈希会报 `File check failed`。**
>
> ⚠️ 两个 DLL 必须成对替换：只换界面 DLL 的话，牌局追踪器 / 卡组统计里的卡名仍是英文。

## 可选：炉石传说盒子适配

如果同时使用**炉石传说盒子（网易）**，它会改写 `client.config`，导致启动器报
`File check failed`。zip 内附带的 `炉石传说盒子适配/一键适配工具.bat` 可让启动器接受盒子写入的配置（回车选 1）；
不用的话则完全不需要运行。该脚本选 2 可还原 SoloStone 原版配置。详见该目录 README。

> 注意：HDT / Firestone 会把 `client.config` 整体覆盖成残缺文件，本脚本不适用；玩 SoloStone 时请不要启动它们。

## 本版内容

- **界面**：2225 处字符串 / 146 个方法（菜单、商店、合成、成就 64 个、欢迎/帮助弹窗、牌局追踪器、卡组统计、经典模式、UI/触控设置等）
- **数据资源**：6 个嵌入资源（392 商品、84 配方、59 NPC 卡组、36 经典卡组、人物简介、NPC 性格）
- **卡牌名**：8333 主表 + 2389 overlay 全部套用官方简中译名（官方库有中文名的覆盖 99.9% / 100%），除 `name` 外零改动
- **术语校准**：163 处专有名词按炉石官方译名重译（Herald→兆示、Raza→拉兹、M.O.T.H.E.R.→纯净圣母、Leyline→魔网…）；84 套配方的玩法说明与起手指南整段重译
- **界面补译**：问题报告弹窗、欢迎礼物卡牌统计、职业名（Demon Hunter→恶魔猎手）、段位名（Silver→白银）与升级横幅、奖励类型（Token/CardBack）、新挑战者 NPC 名、事迹悬浮提示
- **全库审计**：对全部字符串做系统审计，补译 18 个面向玩家的方法（竞技场规则、卡组导入状态、报告预览与导出状态、存档启动提示、卡组操作失败提示、防火墙提示等）。内部配对键（Won/Abandoned/ Loaner: 等）、日志与原生本地化键保持英文不变。
- 加载界面补译：Loading native match... → 正在加载原生对局……、Loading local card definitions... → 正在加载本地卡牌数据……、Exit → 退出；状态键 Loading 与品牌 SOLOSTONE 保持不变。
- **本版新增**：去除屏幕右上角的 `SoloStone Offline Mod` 水印（仅清空显示文本，不影响任何功能或校验）；开包界面按钮 `Flip All` → `全部翻开`（按钮文案与开包过程中的动态文案都补译；内部按钮键 `SoloStoneFlipAllButton` 与日志保留英文）。
- **v1.1 补译**：金色卡牌解锁页（`Premium cards unlocked` → `金色卡牌已解锁` 等）、存档删除失败提示、套牌编辑器与写入失败提示、制作/分解提示、竞技场提示、开包与配方库校验提示、存档删除弹窗（标题/正文/明细）、自绘卡组编辑器/导航/结算界面等 274 处玩家可见文案。比较键、`cardback-`/`heroskin-` 查找前缀及调试日志保持英文不变。
- **一键还原**：安装 / 盒子适配 bat 均加选择菜单，选 2 可还原原版（DLL 从启动器 payload 取回并校验哈希，配置还原 `client.config`），自动备份并同步哈希。

## 校验

```
SoloStone.Plugin.dll   554FC1C4333C5E2A8FEE34C8614D6A4C46F1EB2BEB4A4EFA7F117BBE93A7620D
SabberStoneCore.dll    5AAEDC7DC48FBECFB77D5180ECC51C3017F910A84169A99E7FB6D158DA065A53
```

```powershell
Get-FileHash .\SoloStone.Plugin.dll, .\SabberStoneCore.dll -Algorithm SHA256
```

## 还原 / 回滚

双击 `一键汉化.bat` 选 **2**：脚本从启动器 payload 取回官方 0.6.0 DLL（校验 SHA-256），
把当前中文 DLL 备份为 `*.bak.zh.<时间戳>`，复制原版后同步哈希，启动即恢复英文界面；装回中文双击选 1。
盒子适配的还原用 `炉石传说盒子适配/一键适配工具.bat` 选 2。
手动回滚仍可用游戏目录里的 `*.bak.<时间戳>`，改回原名后运行 `sync_hash.ps1`。

## 说明

- 卡组名是**购买/借用那一刻写进存档**的快照。旧存档里英文版时期买过的卡组仍显示英文名，重新买一次或开新档即可，**不需要为汉化专门开新存档**。
- 有意保留的英文：NPC BattleTag、内部键 / ID / 存档键、8 条官方数据无中文名的调试卡；右上角 `SoloStone Offline Mod` 水印已在本版去除。
- 想自行修改译文或重新生成，见仓库 `zh_CN_translation/`（`rebuild.py` + 各轮工具），版本归档见 `版本归档/`。
