@echo off
title SoloStone 0.6.0 中文补丁 - 一键汉化 / 还原
echo.
echo  SoloStone 0.6.0 简体中文补丁（界面 + 卡牌库）
echo  补丁可以放在任意位置，脚本会自动找到游戏目录并安装。
echo  请确认 SoloStone 启动器和炉石客户端都已关闭。
echo.
echo   1 = 安装中文补丁（默认）
echo   2 = 还原为官方原版（英文界面；自动备份当前中文 DLL）
echo.
set /p mode=请选择 1 或 2，直接回车为 1: 
if "%mode%"=="2" goto restore
if "%mode%"=="1" goto install
goto install

:install
echo.
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0install_zh.ps1"
goto done

:restore
echo.
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0install_zh.ps1" -Restore

:done
echo.
pause
