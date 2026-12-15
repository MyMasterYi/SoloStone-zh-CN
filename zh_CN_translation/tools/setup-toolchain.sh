#!/usr/bin/env bash
# SoloStone 汉化适配的轻量 .NET 工具链（本机 home 配额装不下完整 SDK，全部放 /tmp）
# 已于 2026-12-15 验证：可构建 Yi 的 patch_tool 并 dump SoloStone.Plugin.dll
set -euo pipefail

# 1. .NET 10 运行时（约 80MB）
if [ ! -x /tmp/dotnet-rt/dotnet ]; then
  curl -sSL https://dot.net/v1/dotnet-install.sh -o /tmp/dotnet-install.sh
  bash /tmp/dotnet-install.sh --runtime dotnet --channel 10.0 --install-dir /tmp/dotnet-rt --no-path
fi

# 2. 编译器 + 参考程序集 + Mono.Cecil（NuGet flat container）
mkdir -p /tmp/nuget && cd /tmp/nuget
[ -f toolset.nupkg ] || curl -sSL -o toolset.nupkg https://api.nuget.org/v3-flatcontainer/microsoft.net.compilers.toolset/5.13.0/microsoft.net.compilers.toolset.5.13.0.nupkg
[ -f ref.nupkg ]     || curl -sSL -o ref.nupkg     https://api.nuget.org/v3-flatcontainer/microsoft.netcore.app.ref/10.0.0/microsoft.netcore.app.ref.10.0.0.nupkg
[ -f cecil.nupkg ]   || curl -sSL -o cecil.nupkg   https://api.nuget.org/v3-flatcontainer/mono.cecil/0.11.6/mono.cecil.0.11.6.nupkg
python3 - <<'PY'
import zipfile, os
for n in ['toolset', 'ref', 'cecil']:
    if not os.path.isdir(n):
        zipfile.ZipFile(n + '.nupkg').extractall(n)
PY

# 3. 编译 patch_tool（Program.cs 路径按实际仓库位置调整）
REPO="${1:-/tmp/SoloStone-zh-CN-review}"
mkdir -p /tmp/patchtool
cp /tmp/nuget/cecil/lib/netstandard2.0/Mono.Cecil.dll /tmp/patchtool/
REFS=$(for f in /tmp/nuget/ref/ref/net10.0/*.dll; do printf ' /r:%s' "$f"; done)
/tmp/dotnet-rt/dotnet /tmp/nuget/toolset/tasks/netcore/bincore/csc.dll /nologo /target:exe \
  /out:/tmp/patchtool/patch_tool.dll $REFS /r:/tmp/patchtool/Mono.Cecil.dll \
  "$REPO/zh_CN_translation/patch_tool/Program.cs"
printf '{"runtimeOptions":{"tfm":"net10.0","framework":{"name":"Microsoft.NETCore.App","version":"10.0.0"}}}' \
  > /tmp/patchtool/patch_tool.runtimeconfig.json

echo "OK: /tmp/dotnet-rt/dotnet /tmp/patchtool/patch_tool.dll dump <dll> <out.json>"
