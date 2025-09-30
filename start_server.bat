@echo off
echo 🚀 Starting UEC125 Learning Platform
echo.

cd /d "%~dp0"

echo 📍 Activating virtual environment...
call venv\Scripts\activate.bat

echo 📍 Setting environment variables...
set FLASK_HOST=0.0.0.0
set FLASK_PORT=5100
set FLASK_ENV=development

echo 📍 Starting Flask server...
echo.
echo 🌐 Access URLs:
echo    • Local: http://127.0.0.1:5100
echo    • Network: http://192.168.0.109:5100
echo    • Alternative: http://localhost:5100
echo.
echo 👤 Demo Account:
echo    • Username: demo
echo    • Password: Demo123456
echo.
echo ⏹️  Press Ctrl+C to stop the server
echo.

python run.py
pause