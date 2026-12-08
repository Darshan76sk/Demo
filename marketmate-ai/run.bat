@echo off
setlocal enabledelayedexpansion
cd /d "%~dp0"

echo ==========================================
echo   MarketMate AI - Starting Application
echo ==========================================
echo.

if not exist ".env" (
    if exist ".env.example" (
        copy ".env.example" ".env" >nul
        echo [Setup] Created .env from .env.example
    )
)

set "PYTHON_EXE="
if exist ".venv\Scripts\python.exe" (
    set "PYTHON_EXE=.venv\Scripts\python.exe"
) else if exist "..\.venv\Scripts\python.exe" (
    set "PYTHON_EXE=..\.venv\Scripts\python.exe"
) else (
    where python >nul 2>&1
    if !errorlevel! equ 0 (
        set "PYTHON_EXE=python"
    ) else if exist "%LOCALAPPDATA%\Programs\Python\Python312\python.exe" (
        set "PYTHON_EXE=%LOCALAPPDATA%\Programs\Python\Python312\python.exe"
    )
)

if "%PYTHON_EXE%"=="" (
    echo [Error] Python was not found on this system. Please install Python 3.10+.
    pause
    exit /b 1
)

echo [Using Python] %PYTHON_EXE%

"%PYTHON_EXE%" -c "import flask, pymysql, dotenv, requests" >nul 2>&1
if errorlevel 1 (
    echo [Setup] Installing required Python packages...
    "%PYTHON_EXE%" -m pip install -r requirements.txt
    if errorlevel 1 (
        echo [Error] Failed to install dependencies.
        pause
        exit /b 1
    )
)

echo.
echo [Starting] Opening http://127.0.0.1:5000 in your browser...
echo Press Ctrl+C in this window to stop the server.
echo.

start "" cmd /c "timeout /t 2 /nobreak >nul && start http://127.0.0.1:5000"
"%PYTHON_EXE%" app.py

if errorlevel 1 (
    echo.
    echo [Error] Server exited unexpectedly.
    pause
)
