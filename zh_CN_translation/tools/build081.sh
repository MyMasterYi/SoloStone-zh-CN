#!/usr/bin/env bash
# SoloStone 0.8.1 汉化一键重建：下载官方 DLL -> 工具链 -> 桩 -> 六步流水线 -> verify。
# 用法：bash tools081/build081.sh（源码包）或 bash zh_CN_translation/tools/build081.sh（仓库），无需设 SRC_DIR
#   （或设 SRC_DIR 指向含 zh_CN_translation/ 的目录）
# 产物：/tmp/official/out/SoloStone.Plugin.dll、SabberStoneCore.dll、/tmp/launcher081/SoloStone-zh.exe
# 之后用 tools081/package081.py <版本号> 打包。
set -euo pipefail

# 脚本位置两种布局都支持：源码包 tools081/build081.sh、仓库 zh_CN_translation/tools/build081.sh
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
if [ -z "${SRC_DIR:-}" ]; then
  if [ -d "$SCRIPT_DIR/../zh_CN_translation" ]; then SRC_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"
  elif [ -d "$SCRIPT_DIR/../../zh_CN_translation" ]; then SRC_DIR="$(cd "$SCRIPT_DIR/../.." && pwd)"
  else echo "找不到 zh_CN_translation/，请设 SRC_DIR 指向含它的目录" >&2; exit 1; fi
fi
ZH="$SRC_DIR/zh_CN_translation"
TOOLS_DIR="$SCRIPT_DIR"
OFFICIAL_PLUGIN_SHA="64390D7ABA3DFDBD6EF84E2FA726C27DAE5BB20C8102080EFE9FA408763403F0"
OFFICIAL_CORE_SHA="117FD9204352B26F86E048463E18A49EA3C306355A0E3486BA9A0616337FD521"
OFFICIAL_LAUNCHER_SHA="08725EB1BBF028169F859D057316327EADDC866231597379E0E3AB57B96C2B48"
REL="https://github.com/KeyStarr/SoloStone/releases/download/v0.8.1"

check_sha() { # file expected name
  local actual
  actual=$(sha256sum "$1" | cut -d' ' -f1 | tr 'a-f' 'A-F')
  if [ "$actual" != "$2" ]; then echo "哈希不符: $3 期望 $2 实际 $actual" >&2; exit 1; fi
  echo "哈希 OK: $3"
}

# 1. 官方 DLL（只提取，不运行）：Plugin/Core 来自 Linux 包，启动器来自 Windows 包
mkdir -p /tmp/official/0.8.1/payload/BepInEx/plugins /tmp/official/out /tmp/launcher081 /tmp/stubs
PLUGDIR=/tmp/official/0.8.1/payload/BepInEx/plugins
if [ ! -f "$PLUGDIR/SoloStone.Plugin.dll" ]; then
  curl -sL "$REL/SoloStone-linux-0.8.1.tar.gz" -o /tmp/linux081.tar.gz
  tar -xzf /tmp/linux081.tar.gz -C /tmp \
    SoloStone-linux-0.8.1/payload/BepInEx/plugins/SoloStone.Plugin.dll \
    SoloStone-linux-0.8.1/payload/BepInEx/plugins/SabberStoneCore.dll
  cp /tmp/SoloStone-linux-0.8.1/payload/BepInEx/plugins/*.dll "$PLUGDIR/"
  rm -rf /tmp/SoloStone-linux-0.8.1 /tmp/linux081.tar.gz
fi
check_sha "$PLUGDIR/SoloStone.Plugin.dll" "$OFFICIAL_PLUGIN_SHA" "官方 Plugin"
check_sha "$PLUGDIR/SabberStoneCore.dll" "$OFFICIAL_CORE_SHA" "官方 Core"
if [ ! -f /tmp/launcher081/SoloStone.exe ]; then
  curl -sL "$REL/SoloStone-0.8.1.zip" -o /tmp/win081.zip
  unzip -o -q /tmp/win081.zip SoloStone.exe -d /tmp/launcher081
  rm -f /tmp/win081.zip
fi
check_sha /tmp/launcher081/SoloStone.exe "$OFFICIAL_LAUNCHER_SHA" "官方启动器"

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
cp "$ZH/patch_spec_081.json" /tmp/official/
cp "$ZH/launcher_zh.json" /tmp/launcher081/
rm -rf /tmp/official/data_081 && cp -r "$ZH/data_081" /tmp/official/

# 5. Plugin 六步流水线
cd /tmp/official
REF="$PLUGDIR /tmp/stubs"
$D $P patch  "$PLUGDIR/SoloStone.Plugin.dll" out/step1.dll patch_spec_081.json data_081 $REF
$D $P classzh out/step1.dll out/step2.dll $REF && rm out/step1.dll
$D $P zhcap   out/step2.dll out/step3.dll data_081/capital_zh.json $REF && rm out/step2.dll
$D $P zhret   out/step3.dll out/step4.dll data_081/zh_ret_map.json $REF && rm out/step3.dll
$D $P zhcall  out/step4.dll out/step5.dll data_081/zh_ret_map.json $REF && rm out/step4.dll
$D $P zhmark  out/step5.dll out/SoloStone.Plugin.dll $REF && rm out/step5.dll
$D $P verify  "$PLUGDIR/SoloStone.Plugin.dll" out/SoloStone.Plugin.dll

# 6. Core：替换 facts 卡名资源（资源名与文件名以 data_081/facts/ 为准）
FACTS=$(ls data_081/facts/*.json | head -1)
$D $P res "$PLUGDIR/SabberStoneCore.dll" out/SabberStoneCore.dll \
  "SabberStoneCore.Resources.Facts.violet-hold-2026-09.json" "$FACTS" $REF
$D $P verify "$PLUGDIR/SabberStoneCore.dll" out/SabberStoneCore.dll

# 7. 启动器：字符串替换 + zhlink（底部说明 QQ 群号可点击，GitHub 链接保留）
mkdir -p /tmp/launcher081/empty
$D $P patch /tmp/launcher081/SoloStone.exe /tmp/launcher081/SoloStone-zh-tmp.exe \
  /tmp/launcher081/launcher_zh.json /tmp/launcher081/empty
$D $P zhlink /tmp/launcher081/SoloStone-zh-tmp.exe /tmp/launcher081/SoloStone-zh.exe && rm /tmp/launcher081/SoloStone-zh-tmp.exe
$D $P verify /tmp/launcher081/SoloStone.exe /tmp/launcher081/SoloStone-zh.exe

echo "构建完成：/tmp/official/out/ + /tmp/launcher081/SoloStone-zh.exe"
sha256sum out/SoloStone.Plugin.dll out/SabberStoneCore.dll /tmp/launcher081/SoloStone-zh.exe
