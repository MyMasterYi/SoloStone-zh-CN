# 汉化源码与重建说明（SoloStone 0.7.0 / v2.14）

## 官方文件来源（只提取，不运行官方程序）

- Plugin / Core：上游 Release 的 `SoloStone-linux-0.7.0.tar.gz` 内
  `SoloStone-linux-0.7.0/payload/BepInEx/plugins/` 两个 DLL
  <https://github.com/KeyStarr/SoloStone/releases/download/v0.7.0/SoloStone-linux-0.7.0.tar.gz>
- 启动器：`SoloStone-0.7.0.zip` 根目录 `SoloStone.exe`
  <https://github.com/KeyStarr/SoloStone/releases/download/v0.7.0/SoloStone-0.7.0.zip>

期望 SHA-256（不一致说明上游换包或下载损坏，不要继续）：

- SoloStone.Plugin.dll（官方）: `AFC1E55089857594E43622F069419BD0DA544AA5BE3EE65F16454BC57FF6E172`
- SabberStoneCore.dll（官方）: `1519AD413A7F3AF8755679F6BAD5A0FB5A991E085C5131E0C478F8A604BBF57C`
- SoloStone.exe（官方）: `F73EC30E4C8396D5195F2AD9A1B0A4948F1EC16E37D57449B140200317E726C5`

## 一键重建

在zh_CN_translation 目录运行：

```bash
bash tools/build070.sh
```

它依次：下载并校验官方文件 → 轻量 .NET 工具链（`setup-toolchain.sh`）→ 编译
`zh_CN_translation/patch_tool/Program.cs` → 编译 `tools/stubs/` 三个桩程序集
（Cecil 写回解析外部常量类型用，不进发布包）→ Plugin 六步流水线
patch → classzh → zhcap → zhret → zhcall → zhmark → Core 替换 facts 资源 →
启动器 patch → 全部 verify。

产物在 `/tmp/official/out/` 与 `/tmp/launcher/SoloStone-zh.exe`。
打包：`python3 tools/package070.py <版本号>`（哈希自动注入安装脚本，
prev 允许列表由 `hash_history.json` 滚动生成，打包后自检）。

## 目录

- `zh_CN_translation/`：patch_spec_070.json（界面替换规格）、launcher_zh.json、
  data_070/（商店/NPC/facts 数据）、patch_tool/、安装与同步脚本
- `tools/`：build070.sh、package070.py、setup-toolchain.sh、stubs/、迁移工具
- `CHANGELOG.md`：完整更新日志
