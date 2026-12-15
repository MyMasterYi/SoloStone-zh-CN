@echo off
chcp 936 >nul
title SoloStone - 炉石传说盒子适配（可选）
echo.
echo  反馈 / 交流群：QQ 群 696678494
echo  让 SoloStone 启动器接受炉石传说盒子（网易）写入的 client.config。
echo  注意：HDT / Firestone 是整体覆盖配置，本脚本不适用。
echo  使用前请先退出 SoloStone 启动器和炉石客户端。

:menu
echo.
echo   1 = 适配盒子写入的配置（默认）
echo   2 = 还原 SoloStone 原版 client.config
echo.
set "mode="
set /p mode=请选择 1 或 2，直接回车为 1: 
if "%mode%"=="" goto adapt
if "%mode%"=="1" goto adapt
if "%mode%"=="2" goto restore
echo  输入无效，请输入 1 或 2。
goto menu

:adapt
echo.
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0sync_hdt.ps1" %*
goto done

:restore
echo.
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0sync_hdt.ps1" -Restore

:done
echo.
pause
