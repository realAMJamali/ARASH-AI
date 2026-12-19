@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo ==========================================
echo   ARASH - Bale Qwen3 Chatbot Setup
echo ==========================================
where py >nul 2>nul
if errorlevel 1 (
  echo Python launcher not found. Install Python 3.12 x64 from python.org
  echo During installation enable "Add Python to PATH".
  pause
  exit /b 1
)
py -3.12 --version
if errorlevel 1 (
  echo Python 3.12 not found. Install Python 3.12 x64 first.
  pause
  exit /b 1
)
if not exist ".venv\Scripts\python.exe" (
  py -3.12 -m venv .venv
  if errorlevel 1 goto failed
)
call ".venv\Scripts\activate.bat"
python -m pip install --upgrade pip
if errorlevel 1 goto failed
pip install -r requirements.txt
if errorlevel 1 goto failed
if not exist ".env" copy ".env.example" ".env" >nul
if not exist "storage" mkdir storage
echo.
echo Setup completed.
echo Now edit the .env file and enter your Bale bot token.
pause
exit /b 0
:failed
echo Setup failed. Read the error above.
pause
exit /b 1
