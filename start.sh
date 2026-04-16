#!/bin/bash
# Start both backend and frontend

echo "🚀 Запуск IWM Application..."
echo ""

# Check if node_modules exists in ui
if [ ! -d "ui/node_modules" ]; then
    echo "📦 Установка зависимостей UI..."
    cd ui
    npm install
    cd ..
fi

# Start backend in background
echo "🔷 Запуск Backend на порту 8000..."
cd src
python main.py &
BACKEND_PID=$!
cd ..

sleep 2

# Start frontend
echo "🔶 Запуск Frontend на порту 3000..."
cd ui
npm run dev &
FRONTEND_PID=$!
cd ..

echo ""
echo "✅ Приложение запущено!"
echo ""
echo "📱 Frontend: http://localhost:3000"
echo "🔌 Backend:  http://localhost:8000"
echo "📖 Docs:     http://localhost:8000/docs"
echo ""
echo "Нажмите Ctrl+C для остановки"
echo ""

# Wait for processes
wait $BACKEND_PID $FRONTEND_PID
