@echo off
REM Customer Support Chatbot - Installation Verification Script

echo.
echo ╔══════════════════════════════════════════════════════════════╗
echo ║   Customer Support Chatbot - Project Verification            ║
echo ╚══════════════════════════════════════════════════════════════╝
echo.

REM Check Python installation
echo [1/5] Checking Python installation...
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.11+ from https://www.python.org
    pause
    exit /b 1
)
python --version
echo ✓ Python found
echo.

REM Check project files
echo [2/5] Verifying project files...
set files=main.py requirements.txt config\config.json src\chatbot_core.py src\nlp_engine.py src\crm_service.py src\analytics_service.py src\api_server.py tests\test_chatbot.py examples.py README.md API_DOCUMENTATION.md QUICKSTART.md Dockerfile .gitignore .env.example
setlocal enabledelayedexpansion
set missing=0
for %%f in (%files%) do (
    if not exist "%%f" (
        echo ✗ Missing: %%f
        set /a missing=!missing!+1
    )
)
if %missing% equ 0 (
    echo ✓ All project files present
) else (
    echo ✗ %missing% files missing
    echo Please ensure you're in the correct directory
    pause
    exit /b 1
)
echo.

REM Check pip
echo [3/5] Checking pip...
pip --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ERROR: pip is not installed
    pause
    exit /b 1
)
pip --version
echo ✓ pip found
echo.

REM Install dependencies
echo [4/5] Installing dependencies...
echo This may take a minute...
pip install -r requirements.txt >nul 2>&1
if %errorlevel% neq 0 (
    echo ERROR: Failed to install dependencies
    echo Try: pip install -r requirements.txt
    pause
    exit /b 1
)
echo ✓ Dependencies installed successfully
echo.

REM Verify imports
echo [5/5] Verifying Python imports...
python -c "from src.chatbot_core import ChatbotCore; from src.nlp_engine import NLPEngine; from src.crm_service import MockCRMService; from src.analytics_service import AnalyticsService" >nul 2>&1
if %errorlevel% neq 0 (
    echo ERROR: Failed to import chatbot modules
    pause
    exit /b 1
)
echo ✓ All imports successful
echo.

REM Success
echo ╔══════════════════════════════════════════════════════════════╗
echo ║              ✓ SETUP VERIFICATION COMPLETE                   ║
echo ║                                                                ║
echo ║  Your chatbot is ready to run!                               ║
echo ║                                                                ║
echo ║  To start the server, run:                                   ║
echo ║     python main.py                                            ║
echo ║                                                                ║
echo ║  The API will be available at:                               ║
echo ║     http://localhost:5000                                     ║
echo ║                                                                ║
echo ║  API Documentation:                                           ║
echo ║     - API_DOCUMENTATION.md (full reference)                  ║
echo ║     - QUICKSTART.md (5-minute guide)                         ║
echo ║     - README.md (complete guide)                             ║
echo ║                                                                ║
echo ║  Run examples:                                                ║
echo ║     python examples.py                                        ║
echo ║                                                                ║
echo ║  Run tests:                                                   ║
echo ║     pytest tests/ -v                                          ║
echo ╚══════════════════════════════════════════════════════════════╝
echo.

pause
