@echo off
REM Start both backend and frontend on Windows

echo 🚀 Запуск IWM Application...
echo.

REM Check if node_modules exists
if not exist "ui\node_modules" (
    echo 📦 Установка зависимостей UI...
    cd ui
    call npm install
    cd ..
)

REM Start backend
echo 🔷 Запуск Backend на порту 8000...
start "IWM Backend" cmd /k "cd src && python main.py"

timeout /t 2 /nobreak

REM Start frontend
echo 🔶 Запуск Frontend на порту 3000...
start "IWM Frontend" cmd /k "cd ui && npm run dev"

echo.
echo ✅ Приложение запущено!
echo.
echo 📱 Frontend: http://localhost:3000
echo 🔌 Backend:  http://localhost:8000
echo 📖 Docs:     http://localhost:8000/docs
echo.
echo Закройте окна для остановки
echo.

pause
