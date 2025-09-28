@echo off
cd /d "%~dp0"
echo Installing dependencies...
pip install -r requirements.txt

echo.
echo Starting Advanced Process Manager...
python advanced_process_manager.py

pause