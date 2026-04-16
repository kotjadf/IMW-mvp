# 📍 Project Map & Navigation

Визуальный гид по структуре проекта IWM.

## 🗂️ Main Directory Structure

```
c:\Users\df\Documents\VSCode\IWM_algo\
│
├─ 📋 START HERE
│  ├─ README.md                   👈 Main project overview
│  ├─ QUICKSTART.md               👈 5-minute setup guide  
│  ├─ INSTALL.md                  👈 Detailed installation
│  └─ TOUR.md                      👈 You are here!
│
├─ 🏗️ ARCHITECTURE & DESIGN
│  ├─ ARCHITECTURE.md             👈 System design & diagrams
│  └─ docs/                        📁 Full documentation
│     ├─ iwm-goal-assistant-spec.md
│     ├─ iwm-goal-assistant-ux-flow.md
│     ├─ iwm-swipe-onboarding-design.md
│     ├─ iwm-goal-taxonomy.md
│     ├─ iwm-strategy-mapping.md
│     └─ iwm-user-context-signals.md
│
├─ 💻 BACKEND (Python/FastAPI)
│  ├─ src/                        📁 Main API code
│  │  ├─ main.py                  Entry point
│  │  ├─ app.py                   All 8 endpoints
│  │  ├─ config.py                Settings & weights
│  │  ├─ database.py              SQLAlchemy setup
│  │  ├─ models.py                6 ORM models
│  │  ├─ catalogs.py              Card/Goal/Strategy data
│  │  ├─ profiles.py              🧠 Profile computation
│  │  └─ recommendations.py       🧠 Recommendation engines
│  │
│  ├─ tests/                      📁 Test suite
│  │  ├─ test_profiles.py         Profile tests
│  │  └─ test_recommendations.py  Recommendation tests
│  │
│  ├─ data/                       📁 Database
│  │  └─ iwm_dev.db               SQLite (auto-created)
│  │
│  └─ requirements.txt            Dependencies
│
├─ 🎨 FRONTEND (React/TypeScript)
│  ├─ ui/                         📁 Main UI code
│  │  ├─ src/
│  │  │  ├─ App.tsx               Main app component
│  │  │  │
│  │  │  ├─ pages/                📁 Page components
│  │  │  │  ├─ SwipeOnboarding.tsx    👈 Swipe cards page
│  │  │  │  ├─ ProfileSummary.tsx     👈 Profile display
│  │  │  │  ├─ GoalsRecommendation.tsx 👈 Goals page
│  │  │  │  └─ StrategyRecommendation.tsx 👈 Strategies page
│  │  │  │
│  │  │  ├─ components/           📁 Reusable components
│  │  │  │  └─ SwipeCard.tsx      👈 Swipe card (key component)
│  │  │  │
│  │  │  ├─ services/             📁 API communication
│  │  │  │  └─ api.ts             HTTP client & endpoints
│  │  │  │
│  │  │  ├─ main.tsx              React entry point
│  │  │  ├─ index.css             Global styles
│  │  │  └─ main.tsx.d.ts         TypeScript definitions
│  │  │
│  │  ├─ index.html               HTML entry point
│  │  ├─ package.json             npm dependencies
│  │  ├─ vite.config.ts           Build config
│  │  ├─ tailwind.config.js       Design tokens
│  │  ├─ tsconfig.json            TypeScript config
│  │  └─ README.md                UI-specific docs
│  │
│  └─ .env.example                Environment template
│
├─ 🚀 STARTUP SCRIPTS
│  ├─ start.bat                   Windows: All-in-one launcher
│  └─ start.sh                    macOS/Linux: All-in-one launcher
│
└─ 📦 PROJECT FILES
   ├─ .gitignore                  Git ignore rules
   └─ LICENSE.md                  License (if present)
```

---

## 🧠 Core Algorithms Location

| Algorithm | File | Purpose |
|-----------|------|---------|
| Profile computation | `src/profiles.py` | Convert swipes → 7-D vector |
| Goal recommendation | `src/recommendations.py` | Filter & rank goals |
| Strategy recommendation | `src/recommendations.py` | Filter & rank strategies |
| UI swipe handler | `ui/src/components/SwipeCard.tsx` | Detect swipe gestures |

---

## 📊 Data Flow Map

```
User Input (Frontend)
    ↓
[SwipeOnboarding.tsx]
    ├→ User swipes cards
    ├→ Calls: POST /swipe
    └→ Shows ProfileSummary
         ↓
[ProfileSummary.tsx]
    ├→ Displays 7-D profile
    └→ User confirms
         ↓
[GoalsRecommendation.tsx]
    ├→ Calls: GET /goals/recommended
    ├→ User sets % investment
    ├→ Calls: POST /goals/select
    └→ Shows StrategyRecommendation
         ↓
[StrategyRecommendation.tsx]
    ├→ Calls: GET /strategies/recommended
    └→ User completes or restarts
```

Backend processing (↓):
```
FastAPI Backend (src/app.py)
    ↓
[profiles.py] Compute profile from swipes
    ↓
[recommendations.py] Generate goals list
    ├→ Filter by profile applicability
    ├→ Score on 5 factors
    └→ Return top 5
    ↓
[recommendations.py] Generate strategies list
    ├→ Hard filter (constraints)
    ├→ Soft score (6 factors)
    └→ Return top 3
    ↓
[database.py] Save all to SQLite
    ↓
Return JSON to Frontend
```

---

## 🎯 Navigation by Task

### "I want to understand the project"
1. Read [README.md](README.md) (3 min)
2. Read [QUICKSTART.md](QUICKSTART.md) (5 min)
3. Browse [ARCHITECTURE.md](ARCHITECTURE.md) (10 min)

### "I want to run the application"
1. Check [INSTALL.md](INSTALL.md) for setup
2. Run `start.bat` or `bash start.sh`
3. Open http://localhost:3000

### "I want to understand the algorithms"
1. Read `src/profiles.py` (docstrings)
2. Read `src/recommendations.py` (docstrings)
3. Read tests in `tests/` (examples)
4. Check [ARCHITECTURE.md](ARCHITECTURE.md#key-algorithms)

### "I want to change the UI"
1. Edit `ui/src/pages/*.tsx` (pages)
2. Edit `ui/src/components/*.tsx` (components)
3. Modify `ui/tailwind.config.js` (design tokens)
4. See `ui/README.md` for structure

### "I want to modify backend logic"
1. Edit `src/config.py` (weights, settings)
2. Edit `src/catalogs.py` (data)
3. Edit `src/profiles.py` (profile algo)
4. Edit `src/recommendations.py` (recommendation algos)

### "I want to add a new feature"
1. Plan in documentation (update `docs/`)
2. Add data to `src/catalogs.py` if needed
3. Add logic to `src/*.py`
4. Add UI in `ui/src/pages/` or `components/`
5. Write tests in `tests/`

### "I want to connect real data"
1. Replace mock data loader in `src/catalogs.py`
2. Point to your API/database
3. Map schema to existing model structure
4. Update `src/models.py` if needed

---

## 📚 File Reference Table

| File | Type | Lines | Purpose |
|------|------|-------|---------|
| main.py | Backend | 40 | Entry point & server config |
| app.py | Backend | 450 | All REST endpoints |
| config.py | Backend | 90 | Settings & constants |
| models.py | Backend | 300 | SQLAlchemy models |
| profiles.py | Backend | 400 | Profile computation |
| recommendations.py | Backend | 600 | Goal & strategy engines |
| catalogs.py | Backend | 600 | Mock card/goal/strategy data |
| App.tsx | Frontend | 120 | Main app logic & flow |
| SwipeCard.tsx | Frontend | 200 | Touch swipe handling |
| SwipeOnboarding.tsx | Frontend | 150 | Swipe page |
| ProfileSummary.tsx | Frontend | 100 | Profile display |
| GoalsRecommendation.tsx | Frontend | 130 | Goals page |
| StrategyRecommendation.tsx | Frontend | 140 | Strategies page |

---

## 🔗 Command Quick Reference

### Backend
```bash
cd src
python main.py              # Run server
pytest ../tests/            # Run tests
```

### Frontend
```bash
cd ui
npm run dev                 # Dev server
npm run build               # Production build
npm run lint                # Lint code
```

### Combined
```bash
start.bat                   # Windows all-in-one
bash start.sh               # macOS/Linux all-in-one
```

---

## 📖 Documentation Map

| Document | Best For | Read Time |
|----------|----------|-----------|
| README.md | Project overview | 5 min |
| QUICKSTART.md | Getting started fast | 5 min |
| INSTALL.md | Detailed setup & troubleshooting | 15 min |
| ARCHITECTURE.md | Understanding system design | 15 min |
| TOUR.md | Finding things (this file!) | 10 min |
| docs/iwm-goal-assistant-spec.md | Understanding product | 20 min |
| docs/iwm-goal-assistant-ux-flow.md | Understanding user journey | 15 min |
| docs/iwm-swipe-onboarding-design.md | Swipe card design details | 15 min |
| ui/README.md | Frontend-specific info | 10 min |
| Code comments | How algorithms work | Variable |

---

## 🎓 Learning Path

### Beginner (30 min)
1. README.md
2. QUICKSTART.md
3. Run the app: `start.bat`

### Intermediate (1 hour)
1. INSTALL.md
2. ARCHITECTURE.md
3. Explore code: `src/profiles.py`

### Advanced (2-3 hours)
1. Read all in `docs/`
2. Read all `.py` files with comments
3. Run tests: `pytest tests/`
4. Modify `src/catalogs.py` or `src/config.py`

### Expert (ongoing)
1. Implement new algorithms
2. Optimize database
3. Build production deployment
4. Integrate with real data sources

---

## 🔑 Key Concepts

| Concept | Location | Details |
|---------|----------|---------|
| **Profile Vector** | `src/profiles.py` | 7 dimensions: readiness, risk, horizon, income, family, entrepreneurial, localization |
| **Swipe Card** | `src/catalogs.py` | Represents persona or context (e.g., "Steady Builder") |
| **Goal** | `src/catalogs.py` | Financial target (e.g., "Capital accumulation") |
| **Strategy** | `src/catalogs.py` | Investment approach (e.g., "Balanced multi-asset") |
| **Hard Constraint** | `src/recommendations.py` | Must pass (e.g., min horizon) |
| **Soft Scoring** | `src/recommendations.py` | Weighted factors (e.g., 30% goal fit) |
| **Confidence Score** | `src/profiles.py` | 0-1 measure of profile clarity |

---

## 🚀 Quick Commands

### Setup
```bash
# Python
python -m venv venv
source venv/bin/activate    # or venv\Scripts\activate on Windows
pip install -r requirements.txt

# Node
cd ui
npm install
```

### Run
```bash
# Backend
cd src && python main.py

# Frontend (new terminal)
cd ui && npm run dev
```

### Test
```bash
pytest tests/
```

### Build
```bash
cd ui && npm run build
```

---

## 📱 Frontend Routes

The app has 5 "screens" (implemented in `ui/src/App.tsx`):

| Route | Component | Purpose |
|-------|-----------|---------|
| welcome | App (welcome section) | Initial greeting |
| swipe | SwipeOnboarding | Swipe cards page |
| profile | ProfileSummary | Profile review |
| goals | GoalsRecommendation | Goal selection |
| strategies | StrategyRecommendation | Strategy view |

---

## 💻 Backend Endpoints

All endpoints in `src/app.py`:

```
POST   /swipe                           Create profile
GET    /profile/{user_id}               Get profile
GET    /goals/recommended/{user_id}     Recommend goals
POST   /goals/select                    Save goal
GET    /strategies/recommended/{user_id} Recommend strategies
GET    /cards                           List all cards
GET    /goals                           List all goals
GET    /health                          Health check
```

---

## 🐛 Common Edits

### Want to change recommendation weights?
→ Edit `src/config.py`, then restart backend

### Want to add new swipe card?
→ Add entry to `SWIPE_CARDS` in `src/catalogs.py`

### Want red buttons instead of blue?
→ Edit `ui/tailwind.config.js` colors

### Want to change from SQLite to PostgreSQL?
→ Edit `DATABASE_URL` in `src/config.py`

---

## 📞 Getting Help

1. Check README.md → Technology Stack
2. Check INSTALL.md → Troubleshooting
3. Read inline code comments
4. Check tests for usage examples
5. Review documentation in `docs/`

---

**Happy coding! 🚀**

If you're looking for something specific, use Ctrl+F to search this file.
