#!/usr/bin/env powershell
# Customer Support Chatbot - Installation Verification Script (PowerShell)

Write-Host ""
Write-Host "╔══════════════════════════════════════════════════════════════╗" -ForegroundColor Cyan
Write-Host "║   Customer Support Chatbot - Project Verification            ║" -ForegroundColor Cyan
Write-Host "╚══════════════════════════════════════════════════════════════╝" -ForegroundColor Cyan
Write-Host ""

# Check Python installation
Write-Host "[1/5] Checking Python installation..." -ForegroundColor Yellow
try {
    $pythonVersion = python --version 2>&1
    Write-Host "✓ Python found: $pythonVersion" -ForegroundColor Green
} catch {
    Write-Host "✗ ERROR: Python is not installed or not in PATH" -ForegroundColor Red
    Write-Host "Please install Python 3.11+ from https://www.python.org" -ForegroundColor Red
    Read-Host "Press Enter to exit"
    exit 1
}
Write-Host ""

# Check project files
Write-Host "[2/5] Verifying project files..." -ForegroundColor Yellow
$files = @(
    "main.py",
    "requirements.txt",
    "config/config.json",
    "src/chatbot_core.py",
    "src/nlp_engine.py",
    "src/crm_service.py",
    "src/analytics_service.py",
    "src/api_server.py",
    "tests/test_chatbot.py",
    "examples.py",
    "README.md",
    "API_DOCUMENTATION.md",
    "QUICKSTART.md",
    "Dockerfile",
    ".gitignore",
    ".env.example"
)

$missing = 0
foreach ($file in $files) {
    if (-not (Test-Path $file)) {
        Write-Host "✗ Missing: $file" -ForegroundColor Red
        $missing++
    }
}

if ($missing -eq 0) {
    Write-Host "✓ All project files present" -ForegroundColor Green
} else {
    Write-Host "✗ $missing files missing" -ForegroundColor Red
    Write-Host "Please ensure you're in the correct directory" -ForegroundColor Red
    Read-Host "Press Enter to exit"
    exit 1
}
Write-Host ""

# Check pip
Write-Host "[3/5] Checking pip..." -ForegroundColor Yellow
try {
    $pipVersion = pip --version 2>&1
    Write-Host "✓ pip found: $pipVersion" -ForegroundColor Green
} catch {
    Write-Host "✗ ERROR: pip is not installed" -ForegroundColor Red
    Read-Host "Press Enter to exit"
    exit 1
}
Write-Host ""

# Install dependencies
Write-Host "[4/5] Installing dependencies..." -ForegroundColor Yellow
Write-Host "This may take a minute..." -ForegroundColor Gray
pip install -r requirements.txt -q 2>&1 | Out-Null
if ($LASTEXITCODE -eq 0) {
    Write-Host "✓ Dependencies installed successfully" -ForegroundColor Green
} else {
    Write-Host "✗ ERROR: Failed to install dependencies" -ForegroundColor Red
    Write-Host "Try: pip install -r requirements.txt" -ForegroundColor Yellow
    Read-Host "Press Enter to exit"
    exit 1
}
Write-Host ""

# Verify imports
Write-Host "[5/5] Verifying Python imports..." -ForegroundColor Yellow
$importTest = python -c "from src.chatbot_core import ChatbotCore; from src.nlp_engine import NLPEngine; from src.crm_service import MockCRMService; from src.analytics_service import AnalyticsService" 2>&1
if ($LASTEXITCODE -eq 0) {
    Write-Host "✓ All imports successful" -ForegroundColor Green
} else {
    Write-Host "✗ ERROR: Failed to import chatbot modules" -ForegroundColor Red
    Write-Host $importTest -ForegroundColor Red
    Read-Host "Press Enter to exit"
    exit 1
}
Write-Host ""

# Success
Write-Host "╔══════════════════════════════════════════════════════════════╗" -ForegroundColor Green
Write-Host "║              ✓ SETUP VERIFICATION COMPLETE                   ║" -ForegroundColor Green
Write-Host "║                                                                ║" -ForegroundColor Green
Write-Host "║  Your chatbot is ready to run!                               ║" -ForegroundColor Green
Write-Host "║                                                                ║" -ForegroundColor Green
Write-Host "║  To start the server, run:                                   ║" -ForegroundColor Green
Write-Host "║     python main.py                                            ║" -ForegroundColor Green
Write-Host "║                                                                ║" -ForegroundColor Green
Write-Host "║  The API will be available at:                               ║" -ForegroundColor Green
Write-Host "║     http://localhost:5000                                     ║" -ForegroundColor Green
Write-Host "║                                                                ║" -ForegroundColor Green
Write-Host "║  API Documentation:                                           ║" -ForegroundColor Green
Write-Host "║     - API_DOCUMENTATION.md (full reference)                  ║" -ForegroundColor Green
Write-Host "║     - QUICKSTART.md (5-minute guide)                         ║" -ForegroundColor Green
Write-Host "║     - README.md (complete guide)                             ║" -ForegroundColor Green
Write-Host "║                                                                ║" -ForegroundColor Green
Write-Host "║  Run examples:                                                ║" -ForegroundColor Green
Write-Host "║     python examples.py                                        ║" -ForegroundColor Green
Write-Host "║                                                                ║" -ForegroundColor Green
Write-Host "║  Run tests:                                                   ║" -ForegroundColor Green
Write-Host "║     pytest tests/ -v                                          ║" -ForegroundColor Green
Write-Host "╚══════════════════════════════════════════════════════════════╝" -ForegroundColor Green
Write-Host ""

Read-Host "Press Enter to exit"
