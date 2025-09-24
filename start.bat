@echo off
echo Starting AI Desktop Login App...
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo Error: Python is not installed or not in PATH
    echo Please install Python 3.8+ from https://python.org
    pause
    exit /b 1
)

REM Check if Node.js is installed
node --version >nul 2>&1
if errorlevel 1 (
    echo Error: Node.js is not installed or not in PATH
    echo Please install Node.js from https://nodejs.org
    pause
    exit /b 1
)

REM Check if PostgreSQL is running
echo Checking PostgreSQL connection...
python -c "import psycopg2; conn = psycopg2.connect('postgresql://postgres:password@localhost:5432/aidesktop_db')" >nul 2>&1
if errorlevel 1 (
    echo Warning: Cannot connect to PostgreSQL database
    echo Make sure PostgreSQL is running and database 'aidesktop_db' exists
    echo Default connection: postgresql://postgres:password@localhost:5432/aidesktop_db
    echo.
)

REM Setup backend
echo Setting up backend...
cd backend

REM Create virtual environment if it doesn't exist
if not exist "venv" (
    echo Creating virtual environment...
    python -m venv venv
)

REM Activate virtual environment
call venv\Scripts\activate.bat

REM Install dependencies
echo Installing Python dependencies...
pip install -r requirements.txt

REM Run database migrations
echo Running database migrations...
alembic upgrade head

REM Start backend in background
echo Starting backend server...
start "AI Desktop Backend" cmd /k "python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload"

REM Setup and start frontend
cd ..\frontend

REM Install npm dependencies
echo Installing frontend dependencies...
call npm install

REM Start frontend
echo Starting frontend server...
start "AI Desktop Frontend" cmd /k "npm run dev"

echo.
echo ========================================
echo AI Desktop Login App is starting!
echo ========================================
echo Backend: http://localhost:8000
echo Frontend: http://localhost:5173
echo API Docs: http://localhost:8000/docs
echo ========================================
echo.
echo Press any key to exit...
pause >nul