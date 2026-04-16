# 📥 Инструкции по установке IWM

Полное руководство для настройки приложения на вашей машине.

## Системные требования

### Минимальные
- **OS**: Windows 10+, macOS 10.14+, Linux (Ubuntu 18.04+)
- **Python**: 3.8 или выше
- **Node.js**: 18.0 или выше
- **RAM**: 2 GB
- **Дисковое пространство**: 500 MB

### Рекомендуемые
- **Python**: 3.10+
- **Node.js**: 20 LTS
- **RAM**: 4 GB+
- **Дисковое пространство**: 1 GB

## Установка

### 1. Загрузка проекта

```bash
# Если вы клонируете из git
git clone https://github.com/your-repo/iwm_algo.git
cd iwm_algo

# Или если у вас уже есть папка
cd /path/to/iwm_algo
```

### 2. Backend установка

#### Windows

```bash
# Создание виртуального окружения
python -m venv venv
venv\Scripts\activate

# Установка зависимостей
pip install -r requirements.txt
```

#### macOS / Linux

```bash
# Создание виртуального окружения
python3 -m venv venv
source venv/bin/activate

# Установка зависимостей
pip install -r requirements.txt
```

### 3. Frontend установка

```bash
cd ui

# Установка зависимостей
npm install

# Или yarn
yarn install
```

### 4. Проверка установки

```bash
# Backend проверка
python --version        # должно быть 3.8+
pip list | grep fastapi # fastapi должен быть в списке

# Frontend проверка
node --version         # должно быть 18+
npm --version

cd ui
npm list react         # react должен быть в списке
```

## Запуск

### Быстрый запуск (все в одном)

#### Windows
```bash
start.bat
```

#### macOS / Linux
```bash
bash start.sh
```

### Ручной запуск

#### Terminal 1 - Backend
```bash
cd src
python main.py
```

Вы должны увидеть:
```
INFO:     Uvicorn running on http://127.0.0.1:8000
```

#### Terminal 2 - Frontend
```bash
cd ui
npm run dev
```

Вы должны увидеть:
```
  VITE v5.0.0
  Local:   http://localhost:3000/
```

### Доступ

- **UI**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs
- **API ReDoc**: http://localhost:8000/redoc

## Конфигурация

### Backend

Основная конфигурация находится в `src/config.py`:

```python
# Database URL
DATABASE_URL = "sqlite:///./data/iwm_dev.db"

# Recommendation weights
RECOMMENDATION_WEIGHTS = {
    "goal_fit": 0.3,
    "affordability_fit": 0.2,
    "risk_fit": 0.2,
    "horizon_fit": 0.15,
    "liquidity_fit": 0.1,
    "user_experience_fit": 0.05,
}
```

### Frontend

Конфиг находится в `ui/.env`:

```bash
VITE_API_URL=http://localhost:8000
```

Или возьмите шаблон:
```bash
cp ui/.env.example ui/.env
```

## Первый запуск

### Ожидаемое поведение

1. **Backend запускается**
   - Создаёт БД `data/iwm_dev.db`
   - Инициализирует таблицы
   - Слушает на порту 8000

2. **Frontend запускается**
   - Загружает React приложение
   - Подключается к backend
   - Открывается на http://localhost:3000

3. **Приложение работает**
   - Видите страницу "Добро пожаловать"
   - Можете начать свайп профилирования
   - Система сохраняет данные в БД

## Тестирование

### Запуск тестов backend

```bash
# Перейдите в корень проекта
cd /path/to/iwm_algo

# Активируйте виртуальное окружение (если не активировано)
# Windows: venv\Scripts\activate
# macOS/Linux: source venv/bin/activate

# Запустите тесты
pytest tests/

# С учётом покрытия
pytest tests/ --cov=src
```

### Ожидаемый результат
```
tests/test_profiles.py::test_profile_computation_steady_builder PASSED
tests/test_profiles.py::test_profile_computation_ambitious_grower PASSED
tests/test_recommendations.py::test_goal_recommendation_for_steady_builder PASSED
...
============= X passed in Y.ZZs =============
```

## Отладка

### Проблема: "command not found: python"

**Решение**:
```bash
# Используйте python3
python3 --version

# Или добавьте Python в PATH
```

### Проблема: "No module named 'fastapi'"

**Решение**:
```bash
# Убедитесь, что виртуальное окружение активировано
# Windows: venv\Scripts\activate
# macOS/Linux: source venv/bin/activate

# Переустановите зависимости
pip install -r requirements.txt
```

### Проблема: "npm: command not found"

**Решение**:
- Установите Node.js с https://nodejs.org/
- Перезагрузите терминал
- Проверьте: `npm --version`

### Проблема: "Port 3000 is already in use"

**Решение**:
```bash
# Убейте процесс на этом порту
# Windows
netstat -ano | findstr :3000
taskkill /PID <PID> /F

# macOS/Linux
lsof -i :3000
kill -9 <PID>

# Или измените порт в vite.config.ts
```

### Проблема: "Port 8000 is already in use"

**Решение**:
```bash
# Измените в src/main.py
if __name__ == "__main__":
    uvicorn.run("app:app", host="127.0.0.1", port=8001)  # Используйте 8001
```

### Проблема: "CORS error"

**Решение**: Backend должен быть на 8000, UI на 3000. Проверьте:
```bash
# Backend
curl http://localhost:8000/health

# Frontend console (DevTools -> Console)
# Должен видеть запросы к http://localhost:8000
```

### Проблема: База данных повреждена

**Решение**:
```bash
# Удалите старую БД
rm data/iwm_dev.db

# Перезагрузите backend - будет создана новая
python main.py
```

## Очистка и переустановка

### Полная переустановка

```bash
# Backend
rm -rf venv data/iwm_dev.db

# Frontend
cd ui
rm -rf node_modules dist .next

# Переустановка
python -m venv venv
source venv/bin/activate  # или venv\Scripts\activate на Windows
pip install -r requirements.txt

cd ui
npm install
```

## Распространённые задачи

### Изменить рекомендуемые веса

Отредактируйте `src/config.py`:
```python
RECOMMENDATION_WEIGHTS = {
    "goal_fit": 0.35,  # Увеличили
    "affordability_fit": 0.25,
    # ... остальные
}
```

### Добавить новую карточку профиля

Отредактируйте `src/catalogs.py`, добавьте в `SWIPE_CARDS`.

### Добавить новую цель

Отредактируйте `src/catalogs.py`, добавьте в `GOALS`.

### Изменить стиль UI

Отредактируйте `ui/tailwind.config.js` или `ui/src/index.css`.

## Дополнительные ресурсы

- **Быстрый старт**: см. QUICKSTART.md
- **Архитектура**: см. ARCHITECTURE.md
- **API документация**: http://localhost:8000/docs
- **Backend README**: см. README.md
- **Frontend README**: см. ui/README.md

## Поддержка

Если у вас возникли проблемы:

1. Проверьте这里 системные требования
2. Прочитайте раздел "Отладка"
3. Проверьте логи в консоли
4. Откройте DevTools (F12) и посмотрите ошибки

## Успешная установка ✅

Вы знаете, что всё правильно установлено, если:

- ✅ Backend запускается без ошибок на 8000
- ✅ Frontend запускается без ошибок на 3000
- ✅ http://localhost:3000 открывается в браузере
- ✅ Видите страницу "Добро пожаловать"
- ✅ Можете свайпить карточки без ошибок

**Поздравляем! Приложение готово! 🎉**
