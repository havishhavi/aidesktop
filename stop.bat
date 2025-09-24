@echo off
echo Stopping AI Desktop Login App...

REM Kill backend server
for /f "tokens=5" %%a in ('netstat -aon ^| findstr :8000') do taskkill /pid %%a /f >nul 2>&1

REM Kill frontend server  
for /f "tokens=5" %%a in ('netstat -aon ^| findstr :5173') do taskkill /pid %%a /f >nul 2>&1

echo AI Desktop Login App stopped.
pause