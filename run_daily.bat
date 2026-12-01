@echo off
REM Daily scan (swing + intraday) and open the dashboard. Run after 3:45 PM IST.
cd /d "%~dp0"
python main.py all --open
if errorlevel 1 pause
