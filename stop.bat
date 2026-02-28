@echo off
echo =========================================
echo Shutting down Frontend and Backend...
echo =========================================
echo.

:: --- STOP BACKEND (Port 8000) ---
echo Looking for process on Port 8000 (Backend)...
FOR /F "tokens=5" %%T IN ('netstat -a -n -o ^| findstr :8000') DO (
    echo Terminating Backend Process ID: %%T
    taskkill /F /PID %%T >nul 2>&1
)

:: --- STOP FRONTEND (Port 3000) ---
echo.
echo Looking for process on Port 3000 (Frontend)...
FOR /F "tokens=5" %%T IN ('netstat -a -n -o ^| findstr :3000') DO (
    echo Terminating Frontend Process ID: %%T
    taskkill /F /PID %%T >nul 2>&1
)

echo.
echo =========================================
echo Ports 3000 and 8000 have been successfully cleared.
echo =========================================
pause