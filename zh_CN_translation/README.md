# 汉化源码与重建说明（SoloStone 0.8.1 / v3.1.1）

## 官方文件来源（只提取，不运行官方程序）

- Plugin / Core：上游 Release 的 `SoloStone-linux-0.8.1.tar.gz` 内
  `SoloStone-linux-0.8.1/payload/BepInEx/plugins/` 两个 DLL
  <https://github.com/KeyStarr/SoloStone/releases/download/v0.8.1/SoloStone-linux-0.8.1.tar.gz>
- 启动器：`SoloStone-0.8.1.zip` 根目录 `SoloStone.exe`
  <https://github.com/KeyStarr/SoloStone/releases/download/v0.8.1/SoloStone-0.8.1.zip>

期望 SHA-256（不一致说明上游换包或下载损坏，不要继续）：

- SoloStone.Plugin.dll（官方）: `64390D7ABA3DFDBD6EF84E2FA726C27DAE5BB20C8102080EFE9FA408763403F0`
- SabberStoneCore.dll（官方）: `117FD9204352B26F86E048463E18A49EA3C306355A0E3486BA9A0616337FD521`
- SoloStone.exe（官方）: `08725EB1BBF028169F859D057316327EADDC866231597379E0E3AB57B96C2B48`

## 一键重建

在zh_CN_translation 目录运行：

```bash
bash tools/build081.sh
```

它依次：下载并校验官方文件 → 轻量 .NET 工具链（`setup-toolchain.sh`）→ 编译
`zh_CN_translation/patch_tool/Program.cs` → 编译 `tools/stubs/` 三个桩程序集
（Cecil 写回解析外部常量类型用，不进发布包）→ Plugin 六步流水线
patch → classzh → zhcap → zhret → zhcall → zhmark → Core 替换 facts 资源 →
启动器 patch → zhlink（底部说明 QQ 群号可点击链接）→ 全部 verify。

产物在 `/tmp/official/out/` 与 `/tmp/launcher081/SoloStone-zh.exe`。
打包：`python3 tools/package081.py <版本号>`（哈希自动注入安装脚本，
prev 允许列表由 `hash_history.json` 按文件收集 0.8.0/0.8.1 全历史生成，打包后自检）。

## 目录

- `zh_CN_translation/`：patch_spec_081.json（界面替换规格）、launcher_zh.json、
  data_081/（商店/NPC/facts 数据）、patch_tool/、安装与同步脚本
- `tools/`：build081.sh、package081.py、setup-toolchain.sh、stubs/、迁移工具
- `CHANGELOG.md`：完整更新日志
