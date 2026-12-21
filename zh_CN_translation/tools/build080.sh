#!/usr/bin/env bash
# SoloStone 0.8.0 汉化一键重建：下载官方 DLL -> 工具链 -> 桩 -> 六步流水线 -> verify。
# 用法：bash tools080/build080.sh（源码包）或 bash zh_CN_translation/tools/build080.sh（仓库），无需设 SRC_DIR
#   （或设 SRC_DIR 指向含 zh_CN_translation/ 的目录）
# 产物：/tmp/official/out/SoloStone.Plugin.dll、SabberStoneCore.dll、/tmp/launcher/SoloStone-zh.exe
# 之后用 tools080/package080.py <版本号> 打包。
set -euo pipefail

# 脚本位置两种布局都支持：源码包 tools080/build080.sh、仓库 zh_CN_translation/tools/build080.sh
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
if [ -z "${SRC_DIR:-}" ]; then
  if [ -d "$SCRIPT_DIR/../zh_CN_translation" ]; then SRC_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"
  elif [ -d "$SCRIPT_DIR/../../zh_CN_translation" ]; then SRC_DIR="$(cd "$SCRIPT_DIR/../.." && pwd)"
  else echo "找不到 zh_CN_translation/，请设 SRC_DIR 指向含它的目录" >&2; exit 1; fi
fi
ZH="$SRC_DIR/zh_CN_translation"
TOOLS_DIR="$SCRIPT_DIR"
OFFICIAL_PLUGIN_SHA="47EF44203809D6221A2179E79B91288E1B827F8DFD9320E35E1F5E269B19F1EC"
OFFICIAL_CORE_SHA="13DD6CB4BF5FA8EB55E3CE6F8DE371F96C87F7947B2C8C4368217BDEAA154185"
OFFICIAL_LAUNCHER_SHA="BB5F75A04341EF4ACFE481BFFE33A4445A49A34D983333BBDC80A4F598391D38"
REL="https://github.com/KeyStarr/SoloStone/releases/download/v0.8.0"

check_sha() { # file expected name
  local actual
  actual=$(sha256sum "$1" | cut -d' ' -f1 | tr 'a-f' 'A-F')
  if [ "$actual" != "$2" ]; then echo "哈希不符: $3 期望 $2 实际 $actual" >&2; exit 1; fi
  echo "哈希 OK: $3"
}

# 1. 官方 DLL（只提取，不运行）：Plugin/Core 来自 Linux 包，启动器来自 Windows 包
mkdir -p /tmp/official/0.8.0/payload/BepInEx/plugins /tmp/official/out /tmp/launcher /tmp/stubs
PLUGDIR=/tmp/official/0.8.0/payload/BepInEx/plugins
if [ ! -f "$PLUGDIR/SoloStone.Plugin.dll" ]; then
  curl -sL "$REL/SoloStone-linux-0.8.0.tar.gz" -o /tmp/linux080.tar.gz
  tar -xzf /tmp/linux080.tar.gz -C /tmp \
    SoloStone-linux-0.8.0/payload/BepInEx/plugins/SoloStone.Plugin.dll \
    SoloStone-linux-0.8.0/payload/BepInEx/plugins/SabberStoneCore.dll
  cp /tmp/SoloStone-linux-0.8.0/payload/BepInEx/plugins/*.dll "$PLUGDIR/"
  rm -rf /tmp/SoloStone-linux-0.8.0 /tmp/linux080.tar.gz
fi
check_sha "$PLUGDIR/SoloStone.Plugin.dll" "$OFFICIAL_PLUGIN_SHA" "官方 Plugin"
check_sha "$PLUGDIR/SabberStoneCore.dll" "$OFFICIAL_CORE_SHA" "官方 Core"
if [ ! -f /tmp/launcher/SoloStone.exe ]; then
  curl -sL "$REL/SoloStone-0.8.0.zip" -o /tmp/win080.zip
  unzip -o -q /tmp/win080.zip SoloStone.exe -d /tmp/launcher
  rm -f /tmp/win080.zip
fi
check_sha /tmp/launcher/SoloStone.exe "$OFFICIAL_LAUNCHER_SHA" "官方启动器"

# 2. 轻量 .NET 工具链 + 编译 patch_tool
bash "$TOOLS_DIR/setup-toolchain.sh" "$SRC_DIR"
D=/tmp/dotnet-rt/dotnet; P=/tmp/patchtool/patch_tool.dll
REFS=$(for f in /tmp/nuget/ref/ref/net10.0/*.dll; do printf ' /r:%s' "$f"; done)

# 3. 桩程序集（Cecil 写回解析外部常量类型用，不进发布包）
for pair in "Assembly-CSharp" "blizzard.bgsclient" "UnityEngine.CoreModule"; do
  $D /tmp/nuget/toolset/tasks/netcore/bincore/csc.dll /nologo /target:library \
    /out:/tmp/stubs/$pair.dll $REFS "$TOOLS_DIR/stubs/$pair.cs"
done

# 4. 准备规格与数据到流水线约定位置
cp "$ZH/patch_spec_080.json" /tmp/official/
cp "$ZH/launcher_zh.json" /tmp/launcher/
rm -rf /tmp/official/data_080 && cp -r "$ZH/data_080" /tmp/official/

# 5. Plugin 六步流水线
cd /tmp/official
REF="$PLUGDIR /tmp/stubs"
$D $P patch  "$PLUGDIR/SoloStone.Plugin.dll" out/step1.dll patch_spec_080.json data_080 $REF
$D $P classzh out/step1.dll out/step2.dll $REF && rm out/step1.dll
$D $P zhcap   out/step2.dll out/step3.dll data_080/capital_zh.json $REF && rm out/step2.dll
$D $P zhret   out/step3.dll out/step4.dll data_080/zh_ret_map.json $REF && rm out/step3.dll
$D $P zhcall  out/step4.dll out/step5.dll data_080/zh_ret_map.json $REF && rm out/step4.dll
$D $P zhmark  out/step5.dll out/SoloStone.Plugin.dll $REF && rm out/step5.dll
$D $P verify  "$PLUGDIR/SoloStone.Plugin.dll" out/SoloStone.Plugin.dll

# 6. Core：替换 facts 卡名资源（资源名与文件名以 data_080/facts/ 为准）
FACTS=$(ls data_080/facts/*.json | head -1)
$D $P res "$PLUGDIR/SabberStoneCore.dll" out/SabberStoneCore.dll \
  "SabberStoneCore.Resources.Facts.violet-hold-2026-09.json" "$FACTS" $REF
$D $P verify "$PLUGDIR/SabberStoneCore.dll" out/SabberStoneCore.dll

# 7. 启动器：字符串替换 + zhlink（底部说明 QQ 群号可点击，GitHub 链接保留）
mkdir -p /tmp/launcher/empty
$D $P patch /tmp/launcher/SoloStone.exe /tmp/launcher/SoloStone-zh-tmp.exe \
  /tmp/launcher/launcher_zh.json /tmp/launcher/empty
$D $P zhlink /tmp/launcher/SoloStone-zh-tmp.exe /tmp/launcher/SoloStone-zh.exe && rm /tmp/launcher/SoloStone-zh-tmp.exe
$D $P verify /tmp/launcher/SoloStone.exe /tmp/launcher/SoloStone-zh.exe

echo "构建完成：/tmp/official/out/ + /tmp/launcher/SoloStone-zh.exe"
sha256sum out/SoloStone.Plugin.dll out/SabberStoneCore.dll /tmp/launcher/SoloStone-zh.exe
