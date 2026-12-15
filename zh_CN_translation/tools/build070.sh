#!/usr/bin/env bash
# SoloStone 0.7.0 汉化一键重建：下载官方 DLL -> 工具链 -> 桩 -> 六步流水线 -> verify。
# 用法：bash tools070/build070.sh（源码包）或 bash zh_CN_translation/tools/build070.sh（仓库），无需设 SRC_DIR
#   （或设 SRC_DIR 指向含 zh_CN_translation/ 的目录）
# 产物：/tmp/official/out/SoloStone.Plugin.dll、SabberStoneCore.dll、/tmp/launcher/SoloStone-zh.exe
# 之后用 tools070/package070.py <版本号> 打包。
set -euo pipefail

# 脚本位置两种布局都支持：源码包 tools070/build070.sh、仓库 zh_CN_translation/tools/build070.sh
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
if [ -z "${SRC_DIR:-}" ]; then
  if [ -d "$SCRIPT_DIR/../zh_CN_translation" ]; then SRC_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"
  elif [ -d "$SCRIPT_DIR/../../zh_CN_translation" ]; then SRC_DIR="$(cd "$SCRIPT_DIR/../.." && pwd)"
  else echo "找不到 zh_CN_translation/，请设 SRC_DIR 指向含它的目录" >&2; exit 1; fi
fi
ZH="$SRC_DIR/zh_CN_translation"
TOOLS_DIR="$SCRIPT_DIR"
OFFICIAL_PLUGIN_SHA="AFC1E55089857594E43622F069419BD0DA544AA5BE3EE65F16454BC57FF6E172"
OFFICIAL_CORE_SHA="1519AD413A7F3AF8755679F6BAD5A0FB5A991E085C5131E0C478F8A604BBF57C"
OFFICIAL_LAUNCHER_SHA="F73EC30E4C8396D5195F2AD9A1B0A4948F1EC16E37D57449B140200317E726C5"
REL="https://github.com/KeyStarr/SoloStone/releases/download/v0.7.0"

check_sha() { # file expected name
  local actual
  actual=$(sha256sum "$1" | cut -d' ' -f1 | tr 'a-f' 'A-F')
  if [ "$actual" != "$2" ]; then echo "哈希不符: $3 期望 $2 实际 $actual" >&2; exit 1; fi
  echo "哈希 OK: $3"
}

# 1. 官方 DLL（只提取，不运行）：Plugin/Core 来自 Linux 包，启动器来自 Windows 包
mkdir -p /tmp/official/0.7.0/payload/BepInEx/plugins /tmp/official/out /tmp/launcher /tmp/stubs
PLUGDIR=/tmp/official/0.7.0/payload/BepInEx/plugins
if [ ! -f "$PLUGDIR/SoloStone.Plugin.dll" ]; then
  curl -sL "$REL/SoloStone-linux-0.7.0.tar.gz" -o /tmp/linux070.tar.gz
  tar -xzf /tmp/linux070.tar.gz -C /tmp \
    SoloStone-linux-0.7.0/payload/BepInEx/plugins/SoloStone.Plugin.dll \
    SoloStone-linux-0.7.0/payload/BepInEx/plugins/SabberStoneCore.dll
  cp /tmp/SoloStone-linux-0.7.0/payload/BepInEx/plugins/*.dll "$PLUGDIR/"
  rm -rf /tmp/SoloStone-linux-0.7.0 /tmp/linux070.tar.gz
fi
check_sha "$PLUGDIR/SoloStone.Plugin.dll" "$OFFICIAL_PLUGIN_SHA" "官方 Plugin"
check_sha "$PLUGDIR/SabberStoneCore.dll" "$OFFICIAL_CORE_SHA" "官方 Core"
if [ ! -f /tmp/launcher/SoloStone.exe ]; then
  curl -sL "$REL/SoloStone-0.7.0.zip" -o /tmp/win070.zip
  unzip -o -q /tmp/win070.zip SoloStone.exe -d /tmp/launcher
  rm -f /tmp/win070.zip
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
cp "$ZH/patch_spec_070.json" /tmp/official/
cp "$ZH/launcher_zh.json" /tmp/launcher/
rm -rf /tmp/official/data_070 && cp -r "$ZH/data_070" /tmp/official/

# 5. Plugin 六步流水线
cd /tmp/official
REF="$PLUGDIR /tmp/stubs"
$D $P patch  "$PLUGDIR/SoloStone.Plugin.dll" out/step1.dll patch_spec_070.json data_070 $REF
$D $P classzh out/step1.dll out/step2.dll $REF
$D $P zhcap   out/step2.dll out/step3.dll data_070/capital_zh.json $REF
$D $P zhret   out/step3.dll out/step4.dll data_070/zh_ret_map.json $REF
$D $P zhcall  out/step4.dll out/step5.dll data_070/zh_ret_map.json $REF
$D $P zhmark  out/step5.dll out/SoloStone.Plugin.dll $REF
$D $P verify  "$PLUGDIR/SoloStone.Plugin.dll" out/SoloStone.Plugin.dll --skip-il

# 6. Core：替换 facts 卡名资源（资源名与文件名以 data_070/facts/ 为准）
FACTS=$(ls data_070/facts/*.json | head -1)
$D $P res "$PLUGDIR/SabberStoneCore.dll" out/SabberStoneCore.dll \
  "SabberStoneCore.Resources.Facts.violet-hold-2026-09.json" "$FACTS" $REF
$D $P verify "$PLUGDIR/SabberStoneCore.dll" out/SabberStoneCore.dll

# 7. 启动器
mkdir -p /tmp/launcher/empty
$D $P patch /tmp/launcher/SoloStone.exe /tmp/launcher/SoloStone-zh.exe \
  /tmp/launcher/launcher_zh.json /tmp/launcher/empty
$D $P verify /tmp/launcher/SoloStone.exe /tmp/launcher/SoloStone-zh.exe

echo "构建完成：/tmp/official/out/ + /tmp/launcher/SoloStone-zh.exe"
sha256sum out/SoloStone.Plugin.dll out/SabberStoneCore.dll /tmp/launcher/SoloStone-zh.exe
