# SoloStone 0.6.0 简体中文版（成品目录）

这个文件夹是**可以直接用的成品**：两个中文 DLL + 一键汉化脚本，下载到**任意位置**都能运行。
想改译文或重新生成，才需要用到仓库根目录下的 `zh_CN_translation/`。

## 补丁要放在哪？（重要）

**不用解压到游戏目录。** 补丁放在任意位置都行（桌面、下载文件夹、本仓库里都可以）。
运行安装脚本后，它会**自动找到游戏安装目录**，把两个 DLL 复制进去并同步启动器校验哈希。

- 脚本从哪里找游戏：读取 `%LOCALAPPDATA%\SoloStone\install.json` 里的 `clientPath` 字段，
  目标目录是 `<clientPath>\BepInEx\plugins\`。
- 如果没有这个文件，说明还没装 SoloStone 0.6.0，请先安装游戏。

## 两个文件都要装

| 文件 | 内容 | 不装会怎样 |
| --- | --- | --- |
| `SoloStone.Plugin.dll` | 界面文案（菜单、商店、成就、追踪器、卡组统计…） | 界面是英文 |
| `SabberStoneCore.dll` | 卡牌库（facts 里的中文卡名） | 界面中文，但追踪器 / 卡组统计里的卡名是英文 |

⚠️ 两个 DLL 必须成对替换，只装一个会导致卡名或界面仍是英文。

## 安装（推荐：双击脚本）

1. 退出 SoloStone 启动器和炉石客户端。
2. 双击本目录的 `一键汉化.bat`，直接回车选 **1 安装中文补丁**。它会：
   - 自动定位游戏目录（`clientPath`）；
   - 把游戏目录里现有的两个 DLL 备份为 `*.bak.<时间戳>`；
   - 把本目录的两个中文 DLL 复制过去；
   - 同步启动器校验哈希（共 4 处字段），避免 `File check failed`。
3. 启动 SoloStone，界面即为中文。

## 手动安装（不用脚本）

1. 把本目录的两个 DLL 复制到 `<clientPath>\BepInEx\plugins\`（覆盖原文件）。
2. 同步哈希（不同步会报 `File check failed`）。在本目录按住 Shift + 右键选「在此处打开 PowerShell 窗口」，运行：
   ```powershell
   powershell -NoProfile -ExecutionPolicy Bypass -File .\sync_hash.ps1
   ```
   也可以双击仓库根的 `zh_CN_translation\sync_hash.bat`。

## 本版信息

- 适配：SoloStone Alpha 0.6.0 / 炉石客户端 37.2.0.258741
- 界面字符串：2225 处 / 146 个方法
- 数据资源：6 个（商店 392 商品 + 84 配方 + 59 NPC 卡组 + 36 经典卡组 + 人物简介 + NPC 性格）
- 卡牌名：8333 主表 + 2389 overlay 全部套用官方简中（有中文名的覆盖 99.9% / 100%）
- 术语校准：163 处；84 套配方的玩法说明（preview + guide 的 strategy/mulligan 共 168 段）整段重译（Herald→兆示、Raza→拉兹、Merithra→麦琳瑟拉、M.O.T.H.E.R.→纯净圣母、Leyline→魔网…）
- 第 8 版补译：报告问题弹窗正文、欢迎礼物卡牌统计、职业名（Demon Hunter→恶魔猎手）、段位名（Silver→白银）、段位升级横幅、奖励类型（Token/CardBack）、新挑战者 NPC 名
- 第 8 版修订：事迹悬浮提示 Your achievements, points and rewards. → 你的成就、积分与奖励。
- 全 DLL 英文残留补译（18 个方法）：竞技场规则、卡组导入状态、结算无奖励说明、报告预览/导出状态、个人套牌上限、卡组套件、存档启动提示、防火墙提示等；配对键（Won/Abandoned/save-missing/Loaner 等）保持不变
- 加载界面补译：Loading native match... → 正在加载原生对局……、Loading local card definitions... → 正在加载本地卡牌数据……、Exit → 退出（状态键 Loading 与品牌 SOLOSTONE 保持不变）
- v1.1 补译：金色卡牌解锁页、存档删除失败、套牌编辑/写入失败、制作/分解、竞技场、开包与配方库校验存档删除弹窗、自绘卡组编辑器/导航/结算界面等 274 处（比较键与日志不改）

SHA-256

```
SoloStone.Plugin.dll   554FC1C4333C5E2A8FEE34C8614D6A4C46F1EB2BEB4A4EFA7F117BBE93A7620D
SabberStoneCore.dll    5AAEDC7DC48FBECFB77D5180ECC51C3017F910A84169A99E7FB6D158DA065A53
```

校验：

```powershell
Get-FileHash .\SoloStone.Plugin.dll, .\SabberStoneCore.dll -Algorithm SHA256
```

## 版本归档

改动前，`../zh_CN_translation/tools/snapshot.py` 会把当时的 DLL、补丁规格和数据存到仓库根的 `版本归档/vNN_<时间>_<说明>/`，含 `manifest.json`（每个文件的 SHA-256）。改坏了可直接取回任意一版。命名规则见 `版本归档/`：`-pre` 为改前基线、`-rcN` 为中间候选、无后缀为正式版。

## 还原 / 回滚

双击 `一键汉化.bat`，选 **2 还原为官方原版**。脚本会：

- 从启动器 payload 取回官方 0.6.0 的两个 DLL（校验 SHA-256，不依赖游戏目录里可能已被覆盖的 `.bak`）；
- 把当前中文 DLL 备份为 `*.bak.zh.<时间戳>`；
- 复制原版 DLL 并同步哈希，启动后回到英文界面。

想装回中文，再次双击选 1 即可。手动回滚仍可用旧备份：把 `*.bak.<时间戳>` 改名回去，再运行 `sync_hash.ps1`；
或从 `版本归档/` 取对应版本 DLL 复制过来后重跑安装。

## 说明

- 卡组名是**购买/借用那一刻写进存档**的快照。英文版时期买过的卡组，旧存档里仍是英文名
  （如 `Raza Demon Hunter`）；重新买或开新档即可。不必为了汉化专门开新存档。
- 只改显示文本与数据文件里的文本，游戏逻辑、卡牌规则、存档格式都没动。
