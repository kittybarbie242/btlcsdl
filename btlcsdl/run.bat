@echo off
title PhimHay.VN - Bo cong cu khoi dong
echo.
echo  ==========================================
echo   PhimHay.VN - Web Xem Phim Truc Tuyen
echo   BTL Co So Du Lieu - [FULL SERVICES]
echo  ==========================================
echo.

:: 1. Khoi dong Backend (Flask + SQLite)
echo  [1/2] Dang khoi dong Backend Server (Port 5000)...
start /min cmd /c "python app_server.py"
timeout /t 3 /nobreak >nul

:: 2. Khoi dong Frontend (HTTP Server)
echo  [2/2] Dang khoi dong Frontend Server (Port 8000)...
start /min cmd /c "cd web && python -m http.server 8000"
timeout /t 2 /nobreak >nul

:: 3. Mo trinh duyet
echo.
echo  [OK] Tat ca dich vu da san sang!
echo  Trinh duyet se tu dong mo tai: http://localhost:8000
echo.
echo  QUAN TRONG: Vui long khong tat cua so CMD nay khi dang dung web.
echo              Nhan phim bat ky de dung tat ca server...
echo.

start http://localhost:8000/index.html
pause >nul

:: Cleanup khi dong
taskkill /f /im python.exe /t >nul 2>&1
echo  Da dung cac server. Tam biet!
timeout /t 2 >nul
