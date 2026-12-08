@echo off
cd /d "%~dp0"
echo Intercity local demo: http://localhost:8080
echo Press Ctrl+C to stop.
python -B server.py --demo
pause
