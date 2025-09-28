@echo off
title Process Manager Pro - All-in-One System Optimizer
color 0A

echo ==========================================
echo    PROCESS MANAGER PRO
echo    All-in-One System Optimizer
echo ==========================================
echo.
echo Features:
echo - Process Priority Optimization
echo - GPU Performance Optimization  
echo - AI Compute Mode
echo - System Restore
echo - Real-time Process Monitoring
echo.
echo Starting GUI interface...
echo.

cd /d "%~dp0"
python simple_gui.py

echo.
echo Press any key to exit...
pause >nul