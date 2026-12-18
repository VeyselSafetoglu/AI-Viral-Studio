@echo off
chcp 65001 >nul
title AI Viral Studio — Final Version
echo.
echo  ===================================
echo   AI VIRAL STUDIO — Final Version
echo  ===================================
echo.

cd /d "%~dp0"

python main.py
if errorlevel 1 (
    echo.
    echo HATA: Uygulama beklenmedik sekilde kapandi.
    echo Bagimliliklari yüklemek icin:
    echo   pip install -r requirements.txt
    pause
)
