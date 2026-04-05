@echo off
cls
color 0A
title Blue Carbon Registry MRV System - RUNNING

echo.
echo ================================================================
echo.
echo          BLUE CARBON REGISTRY MRV SYSTEM
echo          Blockchain-Based Carbon Monitoring System
echo.
echo ================================================================
echo.
echo  [*] Starting Flask Server...
echo.

cd /d "%~dp0"

REM Start the Flask server
start /B python app.py

REM Wait for server to start
timeout /t 5 /nobreak >nul

echo  [OK] Server Started!
echo.
echo ================================================================
echo.
echo  SERVER IS NOW RUNNING AT: http://localhost:5000
echo.
echo ================================================================
echo.
echo  OPEN THESE PAGES IN YOUR BROWSER:
echo.
echo  [1] Main Dashboard:     http://localhost:5000
echo  [2] Verify Predictions: http://localhost:5000/verify-fix
echo  [3] Auditor Portal:     http://localhost:5000/auditor
echo  [4] Admin Portal:       http://localhost:5000/admin
echo  [5] Reports:            http://localhost:5000/reports
echo  [6] Blockchain Records: http://localhost:5000/blockchain-records
echo.
echo ================================================================
echo.
echo  OPENING BROWSER...
echo.

REM Open browser to main page
start http://localhost:5000

REM Wait a bit
timeout /t 2 /nobreak >nul

REM Open verification page
start http://localhost:5000/verify-fix

echo.
echo  [OK] Browser pages opened!
echo.
echo ================================================================
echo.
echo  YOUR APPLICATION IS READY TO USE!
echo.
echo  - Test predictions on the main page
echo  - Verify fix on the verification page
echo  - Explore all features
echo.
echo  To STOP the server: Press Ctrl+C or close this window
echo.
echo ================================================================
echo.
pause

