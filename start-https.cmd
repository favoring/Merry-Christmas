@echo off
chcp 65001 >nul
title Grand Luxury Tree v17.6 红粉版 - HTTPS 分享
cd /d "%~dp0"
echo.
echo   ==============================================
echo    圣诞树 v17.6 红粉版  -  一键生成公网 HTTPS 链接
echo   ==============================================
echo.
echo   1) 启动本地服务 (8123, 带 gzip)
echo   2) 建立 SSH 隧道，得到一个 https:// 链接
echo.
echo   这个链接可以直接发给别人，手机上也能用手势。
echo   首次加载约 8.5 MB（gzip 后）。
echo   关闭本窗口即结束。
echo.
start "" /min cmd /c "cd /d "%~dp0" && python server.py 8123 127.0.0.1"
timeout /t 3 >nul
echo 正在建立隧道...
echo.
ssh -o StrictHostKeyChecking=no -o UserKnownHostsFile=NUL -o ServerAliveInterval=30 -R 80:127.0.0.1:8123 nokey@localhost.run
