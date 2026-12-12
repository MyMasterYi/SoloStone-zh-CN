# -*- coding: utf-8 -*-
"""
同步 SoloStone 插件 DLL 的 SHA-256 哈希到启动器校验文件。

替换了 BepInEx/plugins/SoloStone.Plugin.dll 之后，启动器会校验 DLL 的哈希，
如果不一致会报 "File check failed"。本脚本自动：

1. 从 install.json 的 clientPath 字段定位游戏实际运行目录，找到 DLL；
2. 计算该 DLL 的 SHA-256；
3. 把哈希写入两个文件里的 4 处字段：
   - install.json  → payload.pluginSha256
   - install.json  → payload.files["BepInEx/plugins/SoloStone.Plugin.dll"]
   - app/payload.json → pluginSha256
   - app/payload.json → files["BepInEx/plugins/SoloStone.Plugin.dll"]

用法：
    python sync_hash.py                 # 自动从 install.json 定位
    python sync_hash.py <DLL路径>        # 手动指定 DLL 路径
    python sync_hash.py --dry-run       # 只计算并显示，不写入
"""

import hashlib
import json
import os
import sys

# 这两个文件在 %LOCALAPPDATA%\SoloStone\ 下
DLL_RELATIVE = "BepInEx/plugins/SoloStone.Plugin.dll"


def find_solostone_dir():
    """从 %LOCALAPPDATA% 定位 SoloStone 数据目录（install.json 所在处）。"""
    local = os.environ.get("LOCALAPPDATA")
    if local:
        candidate = os.path.join(local, "SoloStone")
        if os.path.isfile(os.path.join(candidate, "install.json")):
            return candidate
    raise FileNotFoundError(
        "找不到 %LOCALAPPDATA%\\SoloStone\\install.json，请手动传入 DLL 路径"
    )


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest().upper()


def locate_dll(install_json_path, explicit_dll=None):
    """返回 DLL 的绝对路径。优先用显式传入的路径，否则读 install.json 的 clientPath。"""
    if explicit_dll:
        if not os.path.isfile(explicit_dll):
            raise FileNotFoundError("指定的 DLL 不存在: %s" % explicit_dll)
        return os.path.abspath(explicit_dll)

    with open(install_json_path, "r", encoding="utf-8") as f:
        data = json.load(f)
    client_path = data.get("clientPath")
    if not client_path:
        raise ValueError("install.json 里没有 clientPath 字段")
    dll_path = os.path.join(client_path, *DLL_RELATIVE.split("/"))
    if not os.path.isfile(dll_path):
        raise FileNotFoundError(
            "在 clientPath 下找不到 DLL: %s" % dll_path
        )
    return dll_path


def update_install_json(path, new_hash):
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    payload = data["payload"]
    payload["pluginSha256"] = new_hash
    payload["files"][DLL_RELATIVE] = new_hash
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


def update_payload_json(path, new_hash):
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    data["pluginSha256"] = new_hash
    data["files"][DLL_RELATIVE] = new_hash
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    dry_run = "--dry-run" in sys.argv

    explicit_dll = args[0] if args else None

    solostone_dir = find_solostone_dir()
    install_json = os.path.join(solostone_dir, "install.json")
    payload_json = os.path.join(solostone_dir, "app", "payload.json")

    dll_path = locate_dll(install_json, explicit_dll)
    new_hash = sha256_file(dll_path)

    print("DLL 路径: %s" % dll_path)
    print("新哈希:   %s" % new_hash)

    if dry_run:
        print("\n[--dry-run] 仅计算，未写入任何文件。")
        return

    update_install_json(install_json, new_hash)
    update_payload_json(payload_json, new_hash)

    print("\n已同步 4 处哈希:")
    print("  install.json      → payload.pluginSha256")
    print("  install.json      → payload.files[%s]" % DLL_RELATIVE)
    print("  app/payload.json  → pluginSha256")
    print("  app/payload.json  → files[%s]" % DLL_RELATIVE)
    print("\n完成。可以启动 SoloStone 验证了。")


if __name__ == "__main__":
    try:
        main()
    except (FileNotFoundError, ValueError) as e:
        print("错误: %s" % e, file=sys.stderr)
        sys.exit(1)
