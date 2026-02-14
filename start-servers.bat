@echo off
REM Magnus ERP - Start Servers (Windows Batch)
REM Run this script from Command Prompt or double-click it

echo =========================================
echo   Magnus ERP - Starting Development
echo =========================================
echo.

REM Start Django backend in WSL
echo Starting Django backend on port 8000...
start "Magnus Backend" wsl bash -c "cd /home/alexjut/proyectos/antigravity && python3 manage.py runserver 0.0.0.0:8000"

REM Wait for backend to start
echo Waiting for backend to initialize...
timeout /t 3 /nobreak >nul

REM Start Angular frontend in WSL
echo.
echo Starting Angular frontend on port 4200...
start "Magnus Frontend" wsl bash -c "cd /home/alexjut/proyectos/antigravity/frontend && npm run start"

REM Wait for frontend to compile
echo Waiting for frontend to compile...
timeout /t 5 /nobreak >nul

echo.
echo =========================================
echo   Magnus ERP servers are starting!
echo =========================================
echo.
echo   Frontend:  http://localhost:4200
echo   Backend:   http://localhost:8000
echo   API Docs:  http://localhost:8000/api/schema/swagger-ui/
echo   Admin:     http://localhost:8000/admin/
echo.
echo   Login credentials:
echo     Email:    alexjut@magnus.com
echo     Password: alexjut1030
echo.
echo =========================================
echo   Two terminal windows have been opened
echo   Close them to stop the servers
echo =========================================
echo.
echo Waiting 10 seconds for servers to fully start...
timeout /t 10 /nobreak >nul

echo.
echo Servers should be ready now!
echo Open http://localhost:4200 in your browser
echo.
pause
