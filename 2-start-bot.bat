@echo off
chcp 65001 >nul
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  echo First run 1-setup-windows.bat
  pause
  exit /b 1
)
if not exist ".env" (
  echo .env file is missing. Copy .env.example to .env and set BALE_TOKEN.
  pause
  exit /b 1
)
call ".venv\Scripts\activate.bat"
python -u -m app.main
echo.
echo Bot stopped. If there was an error, read the messages above.
pause
