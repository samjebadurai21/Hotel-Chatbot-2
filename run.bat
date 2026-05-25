@echo off
setlocal EnableDelayedExpansion
REM Hotel Reservation Assistant - Quick Start Script for Windows

echo.
echo =====================================
echo   Hotel Reservation Assistant
echo =====================================
echo.

set "VENV_READY="

REM Use the existing virtual environment when it is healthy.
if exist "venv\Scripts\activate.bat" (
    call venv\Scripts\activate.bat
    python --version >nul 2>&1
    if not errorlevel 1 (
        set "VENV_READY=1"
    ) else (
        echo Existing virtual environment is not usable. Recreating it...
        call venv\Scripts\deactivate.bat >nul 2>&1
        rmdir /s /q venv
    )
) else (
    if exist "venv\" (
        echo Existing virtual environment is incomplete. Recreating it...
        rmdir /s /q venv
    )
)

REM Find a system Python only when creating or repairing the virtual environment.
set "PYTHON_CMD="
if not defined VENV_READY (
    if exist "%LOCALAPPDATA%\Programs\Python\Python312\python.exe" (
        set "PYTHON_CMD=%LOCALAPPDATA%\Programs\Python\Python312\python.exe"
    )

    if not defined PYTHON_CMD (
        where py >nul 2>&1
        if not errorlevel 1 set "PYTHON_CMD=py -3.12"
    )

    if not defined PYTHON_CMD (
        where python >nul 2>&1
        if not errorlevel 1 set "PYTHON_CMD=python"
    )

    if not defined PYTHON_CMD (
        echo Error: Python was not found.
        echo Install Python 3.10+ from https://www.python.org/downloads/windows/
        echo During installation, select "Add python.exe to PATH", then run this script again.
        pause
        exit /b 1
    )

    echo Creating virtual environment...
    !PYTHON_CMD! -m venv venv
    if errorlevel 1 (
        echo Error: Failed to create virtual environment
        echo Make sure Python 3.10+ is installed and available on PATH
        pause
        exit /b 1
    )

    call venv\Scripts\activate.bat
)

python --version >nul 2>&1
if errorlevel 1 (
    echo Error: The virtual environment exists but Python is still not usable.
    echo Delete the venv folder and run this script again:
    echo   rmdir /s /q venv
    pause
    exit /b 1
)

REM Install requirements
echo.
echo Installing dependencies...
pip install -r requirements.txt -q
if errorlevel 1 (
    echo Error: Failed to install dependencies
    pause
    exit /b 1
)

REM Run setup
echo.
echo Setting up environment...
python setup.py
if errorlevel 1 (
    echo Error: Setup failed
    pause
    exit /b 1
)

REM Start the app
echo.
echo =====================================
echo Starting server...
echo =====================================
echo.
echo API will be available at: http://localhost:8000
echo Chat UI at: http://localhost:8000/
echo API docs at: http://localhost:8000/docs
echo.
echo Press Ctrl+C to stop the server
echo.

python main.py
