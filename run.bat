@echo off
title Panacea Concierge Launcher
echo ===================================================
echo     PANACEA CONCIERGE - SECURE PERSONAL HEALTH
echo ===================================================
echo.
echo Installing and verifying requirements...
pip install -r requirements.txt
echo.
echo Starting Flask web API server...
python app/backend/server.py
pause
