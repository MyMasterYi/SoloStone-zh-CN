# 汉化源码与重建说明（SoloStone 0.8.0 / v3.0.4）

## 官方文件来源（只提取，不运行官方程序）

- Plugin / Core：上游 Release 的 `SoloStone-linux-0.8.0.tar.gz` 内
  `SoloStone-linux-0.8.0/payload/BepInEx/plugins/` 两个 DLL
  <https://github.com/KeyStarr/SoloStone/releases/download/v0.8.0/SoloStone-linux-0.8.0.tar.gz>
- 启动器：`SoloStone-0.8.0.zip` 根目录 `SoloStone.exe`
  <https://github.com/KeyStarr/SoloStone/releases/download/v0.8.0/SoloStone-0.8.0.zip>

期望 SHA-256（不一致说明上游换包或下载损坏，不要继续）：

- SoloStone.Plugin.dll（官方）: `47EF44203809D6221A2179E79B91288E1B827F8DFD9320E35E1F5E269B19F1EC`
- SabberStoneCore.dll（官方）: `13DD6CB4BF5FA8EB55E3CE6F8DE371F96C87F7947B2C8C4368217BDEAA154185`
- SoloStone.exe（官方）: `BB5F75A04341EF4ACFE481BFFE33A4445A49A34D983333BBDC80A4F598391D38`

## 一键重建

在zh_CN_translation 目录运行：

```bash
bash tools/build080.sh
```

它依次：下载并校验官方文件 → 轻量 .NET 工具链（`setup-toolchain.sh`）→ 编译
`zh_CN_translation/patch_tool/Program.cs` → 编译 `tools/stubs/` 三个桩程序集
（Cecil 写回解析外部常量类型用，不进发布包）→ Plugin 六步流水线
patch → classzh → zhcap → zhret → zhcall → zhmark → Core 替换 facts 资源 →
启动器 patch → zhlink（底部说明 QQ 群号可点击链接）→ 全部 verify。

产物在 `/tmp/official/out/` 与 `/tmp/launcher/SoloStone-zh.exe`。
打包：`python3 tools/package080.py <版本号>`（哈希自动注入安装脚本，
prev 允许列表由 `hash_history.json` 同 upstream 滚动生成，打包后自检）。

## 目录

- `zh_CN_translation/`：patch_spec_080.json（界面替换规格）、launcher_zh.json、
  data_080/（商店/NPC/facts 数据）、patch_tool/、安装与同步脚本
- `tools/`：build080.sh、package080.py、setup-toolchain.sh、stubs/、迁移工具
- `CHANGELOG.md`：完整更新日志
