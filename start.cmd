@echo off
chcp 65001 >nul
title Grand Luxury Tree v17.6 红粉版 - 本地启动
cd /d "%~dp0"
echo.
echo   Grand Luxury Tree v17.6 红粉版  -  本地启动
echo   ------------------------------------------------
echo   本机访问:  http://127.0.0.1:8123/
echo.
echo   手机访问(需与电脑同一 Wi-Fi):
for /f "tokens=2 delims=:" %%a in ('ipconfig ^| findstr /c:"IPv4 Address"') do echo       http://%%a:8123/
echo.
echo   (手机走 http 无法用手势，需要 https 请用 start-https.cmd)
echo.
start "" /min cmd /c "cd /d "%~dp0" && python server.py 8123 127.0.0.1"
timeout /t 3 >nul
start "" http://127.0.0.1:8123/
python server.py 8123 0.0.0.0
