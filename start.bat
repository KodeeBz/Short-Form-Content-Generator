@echo off
echo =========================================
echo Starting Fullstack Project...
echo =========================================
echo.

:: --- BACKEND SETUP ---
echo [1/2] Setting up Backend...
cd backend

:: Handle the .env file automatically
if not exist ".env" (
    echo Creating .env from .env.example...
    copy .env.example .env
    echo.
    echo =======================================================
    echo ACTION REQUIRED: 
    echo Please open 'backend\.env' and paste your free Groq key.
    echo Once you have saved the file, press any key here.
    echo =======================================================
    pause
)

:: Ensure virtual environment exists
if not exist "venv" (
    echo [WARNING] Forcing Python 3.12 to bypass build errors...
    py -3.12 -m venv venv
)

:: Activate and install dependencies
call venv\Scripts\activate
echo Installing backend dependencies...
pip install -r requirements.txt

:: Start Backend in a new separate terminal window
echo Starting FastAPI backend...
start "Backend - FastAPI" cmd /k "call venv\Scripts\activate && uvicorn main:app --reload --port 8000"

:: --- FRONTEND SETUP ---
echo.
echo [2/2] Setting up Frontend...
cd ../frontend

:: Install Node modules (call is used so the script doesn't exit after npm finishes)
echo Installing frontend dependencies...
call npm install

:: Start Frontend in a new separate terminal window
echo Starting Frontend server...
start "Frontend - Next.js/React" cmd /k "npm run dev"

echo.
echo =========================================
echo Success! Both servers are starting up.
echo.
echo Frontend URL: http://localhost:3000
echo Backend API:  http://localhost:8000
echo API Docs:     http://localhost:8000/docs
echo =========================================
pause