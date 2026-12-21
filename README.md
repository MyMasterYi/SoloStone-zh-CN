# SoloStone 简体中文汉化补丁

为 [SoloStone](https://github.com/KeyStarr/SoloStone)（非官方《炉石传说》离线单人 Mod）制作的简体中文汉化补丁。

**当前版本：v3.0.4，适配 SoloStone Alpha 0.8.0。**

> 上一代 v2.14 适配 SoloStone 0.7.0，已停止更新；0.8 起为主线。旧版可在
> [Releases](https://github.com/MyMasterYi/SoloStone-zh-CN/releases) 历史中找到。

## 快速开始

1. 先把 SoloStone 更新到 **0.8.0**（正常启动旧版，启动器自动更新并备份存档；
   存档会升级到 V29，回滚 0.7 需恢复更新前备份。不要用 Setup 安装器覆盖旧目录）。
2. 到 [Releases](https://github.com/MyMasterYi/SoloStone-zh-CN/releases) 下载
   `SoloStone-0.8.0-zh-CN-v3.0.4.zip`，解压到任意位置。
3. 双击 `一键汉化.bat`，选 `1`（或直接回车）安装。脚本会自动：
   - 定位游戏目录（读 `%LOCALAPPDATA%\SoloStone\install.json`）；
   - 校验当前文件必须是官方 0.8.0（或已装的本汉化 v3.0–v3.0.3），否则中止；
   - 备份原文件，替换两个中文 DLL，同步启动器校验哈希；
   - 汉化启动器 `SoloStone.exe`；
   - 清除下载标记，启动时不再被 SmartScreen 拦截；
   - 询问是否隐藏作者水印（默认显示，见下）；
   - 任一步失败自动回滚到操作前状态。
4. 启动 SoloStone。游戏内语言切到简体中文（Options → SoloStone Options →
   Language）覆盖最全；副本里没有中文语言文件时，先在战网把文本语言设为
   简体中文下载，再用启动器的 Update client copy 更新副本。

还原：双击 `一键汉化.bat` 选 `2`，恢复官方 DLL 与英文启动器。


### 作者水印

水印 `SoloStone Offline Mod` 默认显示。安装时可选择隐藏；之后想改主意，
删除/新建游戏目录下 `BepInEx\config\solostone-hide-watermark.txt` 即可，
重启游戏生效，不用重装补丁。

### 炉石传说盒子适配

用网易炉石传说盒子的用户见 `炉石传说盒子适配/`。适配前会校验
`client.config`（Env/Port/ClientCheck 必须保持本地离线配置），校验不过
会中止，避免拆掉 SoloStone 的离线保护。不适用于 HDT / Firestone
（后续看上游是否适配）。

## 汉化范围（v3.0.4）

上游 0.8.0 已内置简体中文 UI 语言包（189 条）与中文卡牌文本，本补丁
补齐其余硬编码英文与数据：

- **游戏界面**：2982 处方法级字符串替换（384 个方法）+ 104 条全局替换；
  运行时拼接文案（功绩职业名、商店卡包名等）在拼接后替换显示值，
  不动比较键/存档键。
- **0.8 新增内容**：达拉然大劫案、奥丹姆奇兵、探险者协会复活乱斗、
  奈法利安双人合作、狂野扩充至 14 个扩展包、排名宝箱结算。
- **商店与 NPC 数据**：598 件商品描述、141 套配方（含攻略）、
  71 套狂野 NPC 卡组名、NPC 性格与人物简介、新冒险章节名。
- **卡名库**：SabberStoneCore facts 主表 8333、overlay 9126
  改为官方中文名（只改 `name` 字段，记牌器与套牌统计显示中文；
  主表 8 张调试卡保留英文）。
- **启动器**：`SoloStone.exe` 界面与报错文案 946 处替换；底部说明含
  汉化反馈 / 交流群 QQ 群 696678494，群号可点击跳转（作者 GitHub 链接保留）。
- **术语**按国服话术统一：套牌、卡牌包、制作、套牌礼包、外观、排名、
  记牌器、奖励星、借用套牌；扩展包名用官方译名（漫游翡翠梦境、
  安戈洛龟途、穿越时间流、大地的裂变、逃离紫罗兰监狱）。

刻意保留英文：NPC BattleTag、内部键/ID/存档键、日志、原生本地化键。
卡组名是购买/借用时写入存档的快照，旧存档里买过的卡组保持英文，
重新购买或新存档才中文；不需要为汉化专门开新存档。

## 这一版是怎么做的

程序集级补丁：以官方 DLL 为基底，用 Mono.Cecil 按类型、方法、字符串
下标替换文案，替换嵌入数据资源，重写卡名库；不需要重新编译上游源码。

- **原文校验**：翻译规格每条都存英文原文，构建时逐条核对，
  错位/越界直接失败，不会静默生成错位补丁。
- **verify 逐方法比对**：构建产物与官方逐方法比对 IL（16264 个方法），
  只放行预期的字符串、数据资源与插入改动（Plugin 17765 个方法）。
- **拼接替换（zhret/zhcall）**：职业名、卡包名等运行时拼出来的显示文案，
  在拼接/返回后插入替换，校验键与存档键保持原样。
  插入指令前会先展开短跳转，避免偏移溢出损坏方法。
- **启动器群号链接（zhlink）**：给底部说明的 LinkLabel 增加第二个链接
  （群号位置从实际文本计算并断言），点击按 LinkData 分发到加群链接，
  无 LinkData 时走原 GitHub 逻辑；verify 白名单仅限这两个方法。
- **安装安全**：版本哈希白名单、事务回滚、备份保留最近 3 份、
  哈希同步自愈。

## 目录结构

```
SoloStone-zh-CN/
├── README.md
├── LICENSE / LICENSE-ADDITIONAL-PERMISSION.md / NOTICE
├── SoloStone.Plugin.dll        # 0.8 中文成品（与发布包内一致）
├── SabberStoneCore.dll         # 0.8 中文卡名库
├── 炉石传说盒子适配/            # 盒子适配最新版（发布包内也附带）
├── 发布包/                      # v3.0.4 发布 zip + 发布说明
└── zh_CN_translation/          # 汉化源码
    ├── patch_spec_080.json     # 界面翻译规格（含原文校验）
    ├── launcher_zh.json        # 启动器翻译规格
    ├── data_080/               # 商店/NPC/卡名数据
    ├── patch_tool/             # 补丁工具源码
    ├── install_zh.ps1 / sync_hash.ps1
    ├── tools/                  # build080.sh 一键重建、打包、桩程序集
    ├── CHANGELOG.md
    └── README.md               # 重建说明
```

> 成品发布包（两个 DLL + 中文启动器 + 一键汉化脚本）统一从
> [Releases](https://github.com/MyMasterYi/SoloStone-zh-CN/releases) 下载。

## 自己重新生成

见 `zh_CN_translation/README.md`。简言之，在 `zh_CN_translation/` 下运行：

```bash
bash tools/build080.sh
```

它会下载官方 0.8.0 文件并校验哈希、准备轻量 .NET 工具链、编译补丁工具
与桩程序集、跑完六步流水线并 verify。打包：
`python3 tools/package080.py <版本号>`（哈希自动注入安装脚本并自检）。

## 免责声明

- 本项目是非官方粉丝汉化，与暴雪娱乐、网易及 SoloStone 上游作者无关。
- SoloStone 本身是非官方 Mod，要求你已有合法的《炉石传说》客户端；
  本补丁只修改 SoloStone 的插件与启动器文件，不包含任何《炉石传说》
  程序文件、美术或音效资源。卡牌名称等暴雪内容的中文译名归暴雪所有。
- SoloStone 自有代码为 AGPL-3.0-or-later（见 LICENSE 与附加许可）；
  本汉化的修改部分按相同许可提供对应源码（`zh_CN_translation/`）。
- 使用风险自负：安装前请确认 SoloStone 版本为 0.8.0，补丁脚本会自动
  备份，但仍建议自行备份存档。SoloStone 更新后请勿直接套用旧版汉化，
  等本仓库适配新版。
