# 🏗️ Архитектура IWM

## Полная структура проекта

```
iwm_algo/
│
├── 📁 src/                          # Backend приложение (FastAPI)
│   ├── main.py                      # Entry point
│   ├── app.py                       # FastAPI приложение
│   ├── config.py                    # Конфигурация
│   ├── database.py                  # SQLAlchemy настройка
│   ├── models.py                    # ORM модели
│   ├── catalogs.py                  # Данные (cards, goals, strategies)
│   ├── profiles.py                  # Алгоритм профилирования
│   ├── recommendations.py           # Алгоритмы рекомендаций
│   └── __init__.py
│
├── 📁 ui/                           # Frontend приложение (React)
│   ├── src/
│   │   ├── pages/                   # Страницы
│   │   │   ├── SwipeOnboarding.tsx  # Свайп карточек
│   │   │   ├── ProfileSummary.tsx   # Профиль
│   │   │   ├── GoalsRecommendation.tsx
│   │   │   └── StrategyRecommendation.tsx
│   │   ├── components/
│   │   │   └── SwipeCard.tsx        # Swipe компонент
│   │   ├── services/
│   │   │   └── api.ts              # API клиент
│   │   ├── App.tsx                 # Главный компонент
│   │   ├── main.tsx                # Entry point
│   │   └── index.css               # Стили
│   ├── index.html
│   ├── package.json
│   ├── vite.config.ts
│   ├── tailwind.config.js
│   └── README.md
│
├── 📁 tests/                        # Backend тесты
│   ├── test_profiles.py
│   ├── test_recommendations.py
│   └── __init__.py
│
├── 📁 docs/                         # Документация
│   ├── iwm-goal-assistant-spec.md
│   ├── iwm-goal-assistant-ux-flow.md
│   ├── iwm-swipe-onboarding-design.md
│   ├── iwm-goal-taxonomy.md
│   ├── iwm-strategy-mapping.md
│   └── iwm-user-context-signals.md
│
├── 📁 data/                         # SQLite БД (создаётся при первом запуске)
│   └── iwm_dev.db
│
├── requirements.txt                 # Python зависимости
├── README.md                        # Главная readme
├── QUICKSTART.md                    # Быстрый старт
├── ARCHITECTURE.md                  # Этот файл
├── start.sh                         # Linux/Mac стартовый скрипт
└── start.bat                        # Windows стартовый скрипт
```

## Архитектурная диаграмма

```
┌─────────────────────────────────────────────────────────────┐
│                    🖥️ Web Browser                           │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       │ HTTP / WebSocket
                       │
┌──────────────────────▼──────────────────────────────────────┐
│          🎨 Frontend Layer (React + TypeScript)             │
│                                                              │
│  ┌──────────────────────────────────────────────────────┐  │
│  │  Pages (SwipeOnboarding, ProfileSummary, Goals...)  │  │
│  └────────────┬─────────────────────────────┬──────────┘  │
│               │                             │              │
│  ┌────────────▼──────────────┐  ┌──────────▼────────────┐ │
│  │  Components               │  │  Services            │ │
│  │  - SwipeCard              │  │  - api.ts (axios)    │ │
│  │  - Layout                 │  │  - Constants         │ │
│  │  - Animations             │  │                      │ │
│  └───────────────────────────┘  └──────────────────────┘ │
│                                                              │
│  🎨 Tailwind CSS + Animations                              │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       │ REST API (JSON)
                       │ POST /swipe
                       │ GET /profile/{user_id}
                       │ GET /goals/recommended/{user_id}
                       │ GET /strategies/recommended/{user_id}
                       │
┌──────────────────────▼──────────────────────────────────────┐
│        🔌 Backend Layer (FastAPI + Python)                  │
│                                                              │
│  ┌──────────────────────────────────────────────────────┐  │
│  │  API Endpoints (app.py)                              │  │
│  │  - Validations (Pydantic)                            │  │
│  │  - Error handling                                    │  │
│  └────────────┬──────────────────────┬─────────────────┘  │
│               │                      │                     │
│  ┌────────────▼──────────┐  ┌────────▼────────────────┐  │
│  │  Business Logic       │  │  Catalogs & Data       │  │
│  │                       │  │                        │  │
│  │ profiles.py:          │  │ catalogs.py:           │  │
│  │ - ProfileComputation  │  │ - SWIPE_CARDS          │  │
│  │   Engine              │  │ - GOALS                │  │
│  │ - Vote aggregation    │  │ - STRATEGIES           │  │
│  │ - Conflict detection  │  │ - Metadata             │  │
│  │                       │  │                        │  │
│  │ recommendations.py:   │  │                        │  │
│  │ - GoalReccommendation │  │                        │  │
│  │   Engine              │  │                        │  │
│  │ - Strategy            │  │                        │  │
│  │   Recommendation      │  │                        │  │
│  │   Engine              │  │                        │  │
│  └────────────┬──────────┘  └────────┬────────────────┘  │
│               │                      │                     │
│  ┌────────────▼──────────────────────▼─────────────────┐  │
│  │  Database Layer (SQLAlchemy ORM)                    │  │
│  └────────────┬──────────────────────────────────────┘  │
│               │                                           │
└───────────────┼───────────────────────────────────────────┘
                │
                │ SQL Queries
                │
┌───────────────▼───────────────────────────────────────────┐
│  💾 SQLite Database (data/iwm_dev.db)                     │
│                                                            │
│  Tables:                                                   │
│  - user_profiles (7-D profile vector)                    │
│  - swipe_events (audit trail)                            │
│  - goals (goal catalog)                                  │
│  - strategies (strategy catalog)                         │
│  - recommendations (history)                             │
│                                                            │
└────────────────────────────────────────────────────────────┘
```

## Поток данных

### 1️⃣ Onboarding (Свайп)

```
User swipes cards
        │
        ▼
Frontend: SwipeOnboarding component
        │
        ▼
POST /swipe {user_id, card_ids}
        │
        ▼
Backend: ProfileComputationEngine.compute_profile_from_swipes()
        │
        ├─ Vote aggregation per dimension
        ├─ Conflict detection
        ├─ Confidence scoring
        └─ Profile label assignment
        │
        ▼
Save: UserProfile + SwipeEvent records
        │
        ▼
Response: {profile_vector, conflicts, confidence}
        │
        ▼
Frontend: ProfileSummary display
```

### 2️⃣ Goal Recommendation

```
User confirms profile
        │
        ▼
Frontend: GoalsRecommendation component
        │
        ▼
GET /goals/recommended/{user_id}
        │
        ▼
Backend: GoalRecommendationEngine.get_recommended_goals()
        │
        ├─ Filter by profile applicability
        ├─ Score on 5 factors:
        │  ├─ Risk alignment
        │  ├─ Horizon feasibility
        │  ├─ Contribution capacity
        │  ├─ Readiness match
        │  └─ Family fit
        └─ Sort & rank (top 5)
        │
        ▼
Response: [{goal_id, name, score, rank}]
        │
        ▼
Frontend: Show goals with slider for monthly contribution
```

### 3️⃣ Strategy Recommendation

```
User selects goal + monthly %
        │
        ▼
POST /goals/select {user_id, goal_id, monthly_pct}
        │
        ▼
Frontend: StrategyRecommendation component
        │
        ▼
GET /strategies/recommended/{user_id}
        │
        ▼
Backend: StrategyRecommendationEngine.recommend_strategies()
        │
        ├─ Hard filtering (risk, horizon, affordability)
        ├─ Soft scoring (0-100 scale):
        │  ├─ Goal fit (30%)
        │  ├─ Affordability fit (20%)
        │  ├─ Risk fit (20%)
        │  ├─ Horizon fit (15%)
        │  ├─ Liquidity fit (10%)
        │  └─ User experience fit (5%)
        └─ Sort & rank (top 3)
        │
        ▼
Response: [{strategy_id, name, score, risk_level}]
        │
        ▼
Frontend: Show strategies with explanations
```

## Технологический стек

### Backend
- **Framework**: FastAPI 0.104.1
- **Server**: Uvicorn
- **Database**: SQLite + SQLAlchemy ORM
- **Validation**: Pydantic v2
- **Testing**: pytest

### Frontend
- **Framework**: React 18.2
- **Language**: TypeScript 5.3
- **Styling**: Tailwind CSS 3.3
- **Build**: Vite 5.0
- **HTTP Client**: Axios 1.6
- **Icons**: Lucide React 0.294

## Ключевые алгоритмы

### 1. ProfileComputationEngine (src/profiles.py)

**Вход**: Список ID карточек, выбранных пользователем
**Выход**: 7-мерный вектор профиля + конфликты + уверенность

**Алгоритм**:
1. Инициализация счётчиков голосов для каждого из 7 измерений
2. Для каждой карточки: добавление голосов в её измерения
3. Разрешение голосов: большинство выигрывает, при ничьей выбирается "Medium"
4. Обнаружение конфликтов (3 типа)
5. Вычисление уверенности (0-1)
6. Назначение метки профиля (6 персон)
7. Определение кластера вклада (low/medium/high)

### 2. GoalRecommendationEngine (src/recommendations.py)

**Вход**: Профильный вектор + кластер вклада
**Выход**: Top 5 целей с оценками

**Алгоритм**:
1. Фильтрация: только цели применимые к профилю
2. Оценивание на 5 факторов (каждый 0-1):
   - Соответствие риску
   - Осуществимость горизонта
   - Вместимость взноса
   - Готовность к риску
   - Соответствие семье
3. Ранжирование по среднему баллу
4. Возврат Top 5

### 3. StrategyRecommendationEngine (src/recommendations.py)

**Вход**: Goal ID + профильный вектор + % взноса
**Выход**: Top 3 стратегии с оценками

**Алгоритм**:
1. **Hard filtering** (все должны пройти):
   - Минимальный горизонт достаточный
   - Риск-уровень стратегии ≤ аппетит пользователя
   - Доступность средств
   - Соответствие ограничениям
2. **Soft scoring** (0-100):
   - Goal fit (30%)
   - Affordability fit (20%)
   - Risk fit (20%)
   - Horizon fit (15%)
   - Liquidity fit (10%)
   - UX fit (5%)
3. Ранжирование по баллу
4. Возврат Top 3

## Безопасность и лучшие практики

✅ **Валидация**: Все входные данные валидируются Pydantic
✅ **Ошибки**: Правильная обработка с информативными сообщениями
✅ **БД**: SQLAlchemy с индексами для быстрых запросов
✅ **Тестирование**: Unit тесты для критической логики
✅ **Типизация**: Full TypeScript на frontend, type hints на backend
✅ **CORS**: Backend поддерживает CORS для разных портов
✅ **Масштабируемость**: Чистое разделение concern, легко расширяемо

## Развёртывание

### Development
```bash
# Terminal 1
cd src && python main.py

# Terminal 2
cd ui && npm run dev
```

### Production
```bash
# Backend
pip install -r requirements.txt
gunicorn -w 4 -k uvicorn.workers.UvicornWorker src.app:app

# Frontend
npm run build
# Serve dist/ folder with nginx/apache
```

## Масштабирование

Для production:
1. Переместить БД на PostgreSQL
2. Добавить Redis для кэширования каталогов
3. Добавить Celery для async задач
4. Контейнеризация (Docker)
5. API rate limiting
6. Authentication & authorization
7. Logging & monitoring

Текущий MVP готов для небольших пользовательских базовых нагрузок (~1000 активных пользователей).
