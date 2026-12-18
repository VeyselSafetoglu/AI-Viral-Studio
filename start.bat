@echo off
chcp 65001 >nul
title AI Viral Studio
echo.
echo  ===================================
echo   AI VIRAL STUDIO
echo  ===================================
echo.

cd /d "%~dp0"

python main.py
if errorlevel 1 (
    echo.
    echo ERROR: The application closed unexpectedly.
    echo To install required dependencies, run:
    echo   pip install -r requirements.txt
    pause
)
