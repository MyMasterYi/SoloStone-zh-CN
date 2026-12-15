# 可选：与炉石传说盒子（网易）共存

SoloStone 启动器会逐字节校验游戏目录里的 `client.config`。**炉石传说盒子（网易）**启动时会改写这个文件（去掉 `=` 两侧空格、并在末尾追加 `[Log]` 段，但**保留 SoloStone 的全部配置**），导致启动器报：

```
File check failed: client.config, which another tool has changed since setup
```

本目录的脚本让启动器**适配盒子写入的配置**，从而盒子与 SoloStone 可以同时使用。它是**可选**的：不玩盒子的话完全不需要运行。

## 适用范围（重要）

| 工具 | 改写方式 | 本脚本是否有效 |
|---|---|---|
| **炉石传说盒子（网易）** | 在完整配置上追加 `[Log]` 段，`Version` / `Env` / `Port` 都还在 | ✅ 有效，一次适配即可 |
| **HDT / Firestone** | 把文件**整体覆盖**成 26 字节，只剩 `[Log] FileSizeLimit.Int=-1` | ❌ **无效**。适配残缺配置后游戏读不到本地连接地址，进不去。玩 SoloStone 时请不要启动它们 |

脚本只适配当前文件的哈希，无法凭空补回被删除的配置项，所以覆盖式改写不在它的能力范围内。适配前脚本会校验必需项（`Env = 127.0.0.1`、`Port = 1119`、`ClientCheck = 0`、`Version` 存在），残缺配置或指向远程地址的配置会被直接拒绝，不会把校验基准改成破坏离线保护的配置。

## 用法

1. 退出 SoloStone 启动器和炉石客户端。
2. 先正常打开一次炉石传说盒子，让它写入 `client.config`。
3. 双击 **`一键适配工具.bat`**，直接回车选 **1 适配盒子写入的配置**。
4. 再启动 SoloStone，点 Play 即可。

脚本会：

- 备份 `install.json`、`app/payload.json` 和干净配置副本；
- 读取游戏目录当前 `client.config` 的哈希；
- 把该哈希写入 `install.json` 和 `app/payload.json` 的校验记录；
- 把当前配置同步到 `%LOCALAPPDATA%\SoloStone\app\payload\client.config`；
- 最后核对三处哈希一致。

之后盒子每次写入的内容若与上次相同，无需重复运行；若内容变化（例如盒子版本更新），再运行一次即可。

## 恢复原版校验

双击 **`一键适配工具.bat`**，选 **2 还原 SoloStone 原版 client.config** 即可，脚本会自动备份当前配置与两处哈希记录。

也可以手动运行：

```powershell
.\sync_hdt.ps1 -Restore
```

恢复会写回原版 `client.config` 并同步两处校验记录；现有 `Locale` 行会保留（中文用户不会被打回 enUS），哈希按实际写入内容计算。适配/恢复失败时脚本会自动还原备份（含两处 JSON）。

## 注意

- 不要点 SoloStone 启动器右下角的 **"Update client copy..."**；那会让启动器接受被改写的整个客户端，可能破坏 SoloStone 的运行环境。
- 本脚本只改 SoloStone 的本地校验记录和配置副本，**不修改任何汉化 DLL**，也不会联网或改动 GitHub 仓库。
- 重装 SoloStone 后校验记录会重置，需要重新运行本脚本。
