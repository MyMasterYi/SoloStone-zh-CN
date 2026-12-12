@echo off
rem SoloStone 哈希同步（双击运行）
rem 自动同步 DLL 哈希到启动器校验文件，无需安装 Python。
title SoloStone 哈希同步
echo.
echo   1 = 同步当前 DLL 哈希（默认）
echo   2 = 还原官方原版 DLL（英文界面）
echo.
set /p mode=请选择 1 或 2，直接回车为 1: 
if "%mode%"=="2" goto restore
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0sync_hash.ps1" %*
goto done

:restore
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0install_zh.ps1" -Restore

:done
echo.
echo 按任意键关闭窗口...
pause >nul
