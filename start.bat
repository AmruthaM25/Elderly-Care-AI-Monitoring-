@echo off
echo ========================================
echo  🏠 Elderly Care AI Monitoring System
echo ========================================
echo.
echo Starting the AI-powered elderly care system...
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python is not installed or not in PATH
    echo Please install Python 3.8+ and try again
    pause
    exit /b 1
)

REM Check if virtual environment exists
if not exist "venv" (
    echo 📦 Creating virtual environment...
    python -m venv venv
    if errorlevel 1 (
        echo ❌ Failed to create virtual environment
        pause
        exit /b 1
    )
)

REM Activate virtual environment
echo 🔧 Activating virtual environment...
call venv\Scripts\activate.bat

REM Install dependencies
echo 📚 Installing dependencies...
pip install -r requirements.txt
if errorlevel 1 (
    echo ❌ Failed to install dependencies
    pause
    exit /b 1
)

REM Start the application
echo.
echo 🚀 Starting Elderly Care AI System...
echo.
echo ========================================
echo  💡 IMPORTANT NOTES:
echo ========================================
echo  • Grant microphone permissions when prompted
echo  • The system will monitor for emergency situations
echo  • Voice commands: "Hello", "Help", "Emergency"
echo  • Dashboard available at: http://localhost:5000
echo ========================================
echo.

python app.py

pause
