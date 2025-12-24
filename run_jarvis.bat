@echo off
echo Setting up Jarvis 2.0...

:: Check for Python
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo Python is not found in PATH. Please install Python or add it to PATH.
    pause
    exit /b
)

:: Create Venv if not exists
if not exist venv (
    echo Creating virtual environment...
    python -m venv venv
)

:: Activate and Install
echo Activating environment and installing dependencies...
call venv\Scripts\activate
pip install -r requirements.txt

:: Run
echo Starting Jarvis...
python main.py
pause
