# tools/ — 补丁规格与译表的生成脚本

这些脚本用于生成本项目的**方法级精确替换表**、数据译文和中文卡牌库，
日常使用汉化不需要运行它们（直接用 `一键汉化.bat` 部署，或用 `rebuild.py` 重建即可）。
只有在「上游又出了新版本」或「想大改译文」时才需要。

## 准备

设一个工作目录放中间产物（默认就是本 `tools/` 目录，也可用 `SOLOSTONE_WORK` 指定别的目录）：

```bash
export SOLOSTONE_WORK=/path/to/work          # 可选
export SOLOSTONE_UPSTREAM=/path/to/SoloStone # 上游源码仓库
```

需要官方程序集的元数据导出（用 `../patch_tool/` 的 `dump` 命令）：

```bash
dotnet ../patch_tool/bin/Debug/net10.0/patch_tool.dll dump <官方 0.6.0 DLL> $SOLOSTONE_WORK/en060.json
```

- `<官方 0.6.0 DLL>`：SHA-256 必须是 `2225A89C…`。

## 脚本与顺序

| 脚本 | 输入 | 输出 | 作用 |
|------|------|------|------|
| `align.py` | `en060.json` + 译文表 | `ui_mapping.json` `ui_mapping_lowconf.json` | 按方法内 `ldstr` 序列整理「英文→中文」译文映射，并标注低置信项 |
| `gen_spec.py` | `en060.json` `../zh_060.py` | `patch_spec.json` | 生成方法级精确替换表 + 新增文案替换表 |
| `apply_zh.py` | `en060.json` `ui_mapping.json` `data060_zh/` `../zh_060.py` | 就地更新 `data060_zh/`、`ui_mapping_060.json` | 校验并应用 0.6 新增译文，扫描残留英文 |

把生成的 `patch_spec.json` 和 `data060_zh/` 复制到 `../` 对应位置（`patch_spec.json`、`data_060/`），
再运行 `python ../rebuild.py --official <官方 0.6.0 DLL>` 即可。

## 注意事项

- `patch_spec.json` 里的 `methodReplacements` 键是 **en060 dump 中 methods 数组的下标**，
  与官方 DLL 版本强绑定。换上游版本必须重跑 `dump` + `gen_spec.py`。
- 每次重建都要跑 `patch_tool verify`，并人工检查「改动位置清单」，
  确认 `Career` / `Collection` / `Diamond` 这类兼作逻辑常量的词没被全局误改。
- `align.py` 会剔除明显误配（如单独的 `.` 被错配成整句中文）；低置信项请人工复核。
