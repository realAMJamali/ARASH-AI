@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo ==== Python ====
where python
python --version
echo.
echo ==== Ollama models ====
ollama list
echo.
echo ==== Ollama API ====
curl -s http://127.0.0.1:11434/api/tags
echo.
echo.
echo ==== Project ====
if exist ".env" (echo .env exists) else (echo .env missing)
if exist ".venv\Scripts\python.exe" (echo Virtual environment exists) else (echo Virtual environment missing)
pause
