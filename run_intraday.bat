@echo off
REM Intraday ORB/VWAP scan on delayed data, then open the dashboard.
cd /d "%~dp0"
python main.py intraday --open
if errorlevel 1 pause
