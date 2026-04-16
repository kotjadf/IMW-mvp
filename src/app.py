"""
FastAPI application for IWM Goal Assistant MVP.

Provides REST API endpoints for swipe onboarding, goal selection, and strategy recommendations.
"""

from typing import Dict, List, Optional, Any
from datetime import datetime
import copy
from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from sqlalchemy.orm import Session

from database import get_db, init_db
from models import UserProfile, SwipeEvent, Goal, Strategy, Recommendation, Product
from profiles import ProfileComputationEngine
from recommendations import GoalRecommendationEngine, StrategyRecommendationEngine
from catalogs import SWIPE_CARDS, GOALS, STRATEGIES, INDUSTRY_GROUPS
from products_importer import import_products_from_docx
from invest_profile_engine import QUESTIONNAIRE, normalize_answers, compute_profile, propose_products, build_portfolio
import config


# ============================================================================
# PYDANTIC MODELS (Request/Response schemas)
# ============================================================================

class SwipeRequest(BaseModel):
    """Request model for swipe card selection."""
    user_id: str
    card_ids: List[str]  # Sequence of card IDs swiped by user


class SwipeResponse(BaseModel):
    """Response model after swipe sequence."""
    user_id: str
    profile_vector: dict
    profile_label: str
    contribution_cluster: str
    conflicts: List[str]
    confidence: float


class ProfileConfirmationRequest(BaseModel):
    """Request to confirm computed profile."""
    user_id: str
    adjustment_dimension: Optional[str] = None  # If user wants to adjust one dimension
    adjustment_value: Optional[str] = None


class GoalRecommendationResponse(BaseModel):
    """Response with recommended goals."""
    goals: List[dict]


class GoalSelectionRequest(BaseModel):
    """Request to select a goal."""
    user_id: str
    goal_id: str
    monthly_contribution_pct: float


class StrategyRecommendationResponse(BaseModel):
    """Response with recommended strategies."""
    goal_id: str
    strategies: List[dict]


class ProductImportRequest(BaseModel):
    """Request model for local DOCX import into products table."""
    file_path: str
    truncate_existing: bool = False


class InvestProfileProposalRequest(BaseModel):
    """Request with InvestProfile questionnaire answers for product proposal."""
    answers: Dict[str, Any]
    limit: int = 5


class InvestProfileProposalResponse(BaseModel):
    """Response with computed profile and proposed existing products."""
    profile: Dict[str, Any]
    products: List[Dict[str, Any]]
    portfolio: Dict[str, Any]


class ProfilePreferencesRequest(BaseModel):
    """Request model for user ethical preferences and investment constraints."""
    industries: Dict[str, Any]
    constraints: Dict[str, Any]


class ProfilePreferencesResponse(BaseModel):
    """Response model for profile preferences."""
    user_id: str
    profile_preferences: Dict[str, Any]


DEFAULT_PROFILE_PREFERENCES = {
    "industries": {
        "selected_groups": [],
        "selected_items": [],
    },
    "constraints": {
        "esg_importance": "medium",
        "income_preference": "balanced",
        "tax_residency": "unspecified",
        "liquidity_days": 30,
        "allow_leverage_derivatives": False,
        "max_drawdown_pct": 20,
    },
}


def _get_allowed_industry_items() -> set:
    items = set()
    for group_data in INDUSTRY_GROUPS.values():
        group_items = group_data.get("items", {})
        for item_id in group_items.keys():
            items.add(item_id)
    return items


def _normalize_profile_preferences(raw_preferences: Optional[Dict[str, Any]]) -> Dict[str, Any]:
    """Return validated preference payload with defaults for missing fields."""
    if not raw_preferences:
        return copy.deepcopy(DEFAULT_PROFILE_PREFERENCES)

    industries = raw_preferences.get("industries", {})
    constraints = raw_preferences.get("constraints", {})

    selected_groups = industries.get("selected_groups", [])
    selected_items = industries.get("selected_items", [])

    if not isinstance(selected_groups, list) or not all(isinstance(v, str) for v in selected_groups):
        raise ValueError("industries.selected_groups must be a list of strings")

    if not isinstance(selected_items, list) or not all(isinstance(v, str) for v in selected_items):
        raise ValueError("industries.selected_items must be a list of strings")

    known_groups = set(INDUSTRY_GROUPS.keys())
    unknown_groups = [v for v in selected_groups if v not in known_groups]
    if unknown_groups:
        raise ValueError(f"Unknown industry groups: {unknown_groups}")

    allowed_items = _get_allowed_industry_items()
    unknown_items = [v for v in selected_items if v not in allowed_items]
    if unknown_items:
        raise ValueError(f"Unknown industry items: {unknown_items}")

    merged_constraints = DEFAULT_PROFILE_PREFERENCES["constraints"].copy()
    merged_constraints.update(constraints if isinstance(constraints, dict) else {})

    expanded_items = set(selected_items)
    for group_id in selected_groups:
        group_items = INDUSTRY_GROUPS[group_id].get("items", {})
        expanded_items.update(group_items.keys())

    return {
        "industries": {
            "selected_groups": sorted(set(selected_groups)),
            "selected_items": sorted(expanded_items),
        },
        "constraints": merged_constraints,
    }


# ============================================================================
# FASTAPI APPLICATION
# ============================================================================

app = FastAPI(
    title="IWM Goal Assistant API",
    description="MVP API for swipe-based financial goal and strategy recommendation",
    version="0.1.0",
)

# Allow local frontend dev servers to call the API from browser.
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:4020",
        "http://127.0.0.1:4020",
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "http://localhost:3001",
        "http://127.0.0.1:3001",
        "http://localhost:3002",
        "http://127.0.0.1:3002",
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_origin_regex=r"https?://(localhost|127\.0\.0\.1):\d+",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
async def startup_event():
    """Initialize database on application startup."""
    init_db()
    print("✓ Application started")


# ============================================================================
# SWIPE ONBOARDING ENDPOINTS
# ============================================================================

@app.post("/swipe", response_model=SwipeResponse)
def process_swipes(request: SwipeRequest, db: Session = Depends(get_db)):
    """
    Process user swipe sequence and compute profile.
    
    Algorithm Flow:
    ---------------
    1. Validate input (user_id, at least 2 card_ids)
    2. Compute profile from card sequence using ProfileComputationEngine
    3. Save profile to database
    4. Log each swipe event for auditing
    5. Return computed profile with conflicts if any
    
    Args:
        request: SwipeRequest with user_id and card_ids
        db: Database session
    
    Returns:
        SwipeResponse with profile vector, label, conflicts, confidence
    """
    
    try:
        # Step 1: Validate
        if not request.user_id or not request.card_ids:
            raise ValueError("user_id and card_ids required")
        
        # Step 2: Compute profile using engine
        engine = ProfileComputationEngine()
        profile_result = engine.compute_profile_from_swipes(request.card_ids)
        
        # Step 3: Save or update user profile in database
        user_profile = db.query(UserProfile).filter(
            UserProfile.user_id == request.user_id
        ).first()
        
        if not user_profile:
            user_profile = UserProfile(user_id=request.user_id)
            db.add(user_profile)
        
        # Update profile fields
        user_profile.financial_readiness = profile_result["profile_vector"]["financial_readiness"]
        user_profile.risk_appetite = profile_result["profile_vector"]["risk_appetite"]
        user_profile.time_horizon = profile_result["profile_vector"]["time_horizon"]
        user_profile.income_stability = profile_result["profile_vector"]["income_stability"]
        user_profile.family_responsibility = profile_result["profile_vector"]["family_responsibility"]
        user_profile.entrepreneurial_spirit = profile_result["profile_vector"]["entrepreneurial_spirit"]
        user_profile.localization = profile_result["profile_vector"]["localization"]
        user_profile.contribution_cluster = profile_result["contribution_cluster"]
        user_profile.profile_label = profile_result["profile_label"]
        user_profile.swipe_sequence = request.card_ids
        
        db.commit()
        
        # Step 4: Log swipe events
        for position, card_id in enumerate(request.card_ids, 1):
            swipe_event = SwipeEvent(
                user_id=request.user_id,
                card_id=card_id,
                sequence_position=position,
            )
            db.add(swipe_event)
        
        db.commit()
        
        # Step 5: Return response
        return SwipeResponse(
            user_id=request.user_id,
            profile_vector=profile_result["profile_vector"],
            profile_label=profile_result["profile_label"],
            contribution_cluster=profile_result["contribution_cluster"],
            conflicts=profile_result["conflicts"],
            confidence=profile_result["confidence"],
        )
    
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.get("/profile/{user_id}")
def get_user_profile(user_id: str, db: Session = Depends(get_db)):
    """
    Retrieve user's computed profile.
    
    Args:
        user_id: User identifier
        db: Database session
    
    Returns:
        User profile dict or 404 if not found
    """
    user = db.query(UserProfile).filter(UserProfile.user_id == user_id).first()
    
    if not user:
        raise HTTPException(status_code=404, detail=f"User {user_id} not found")
    
    return {
        "user_id": user.user_id,
        "profile_label": user.profile_label,
        "financial_readiness": user.financial_readiness,
        "risk_appetite": user.risk_appetite,
        "time_horizon": user.time_horizon,
        "income_stability": user.income_stability,
        "family_responsibility": user.family_responsibility,
        "entrepreneurial_spirit": user.entrepreneurial_spirit,
        "localization": user.localization,
        "contribution_cluster": user.contribution_cluster,
        "profile_preferences": _normalize_profile_preferences(user.profile_preferences),
    }


@app.get("/profile/preferences/catalog")
def get_profile_preferences_catalog():
    """Return grouped industry catalog used by preference setup UI."""
    return {
        "industry_groups": INDUSTRY_GROUPS,
    }


@app.post("/profile/{user_id}/preferences", response_model=ProfilePreferencesResponse)
def update_profile_preferences(
    user_id: str,
    request: ProfilePreferencesRequest,
    db: Session = Depends(get_db),
):
    """Store user profile preferences including excluded industries and constraints."""
    user = db.query(UserProfile).filter(UserProfile.user_id == user_id).first()

    if not user:
        raise HTTPException(status_code=404, detail=f"User {user_id} not found")

    payload = request.model_dump() if hasattr(request, "model_dump") else request.dict()
    normalized = _normalize_profile_preferences(payload)
    user.profile_preferences = normalized
    db.commit()

    return ProfilePreferencesResponse(
        user_id=user_id,
        profile_preferences=normalized,
    )


@app.get("/profile/{user_id}/preferences", response_model=ProfilePreferencesResponse)
def get_profile_preferences(user_id: str, db: Session = Depends(get_db)):
    """Fetch saved profile preferences or defaults when none were set."""
    user = db.query(UserProfile).filter(UserProfile.user_id == user_id).first()

    if not user:
        raise HTTPException(status_code=404, detail=f"User {user_id} not found")

    return ProfilePreferencesResponse(
        user_id=user_id,
        profile_preferences=_normalize_profile_preferences(user.profile_preferences),
    )


# ============================================================================
# GOAL RECOMMENDATION ENDPOINTS
# ============================================================================

@app.get("/goals/recommended/{user_id}", response_model=GoalRecommendationResponse)
def recommend_goals(user_id: str, db: Session = Depends(get_db)):
    """
    Get recommended goals for a user based on their profile.
    
    Algorithm:
    ----------
    1. Retrieve user's profile from database
    2. Call GoalRecommendationEngine to get recommended goals
    3. Rank and return top 5 goals by fit score
    
    Args:
        user_id: User identifier
        db: Database session
    
    Returns:
        GoalRecommendationResponse with ranked goal list
    """
    
    # Step 1: Get user profile
    user = db.query(UserProfile).filter(UserProfile.user_id == user_id).first()
    
    if not user:
        raise HTTPException(status_code=404, detail=f"User {user_id} not found")
    
    # Step 2: Build profile vector from user data
    profile_vector = {
        "profile_label": user.profile_label,
        "financial_readiness": user.financial_readiness,
        "risk_appetite": user.risk_appetite,
        "time_horizon": user.time_horizon,
        "income_stability": user.income_stability,
        "family_responsibility": user.family_responsibility,
        "entrepreneurial_spirit": user.entrepreneurial_spirit,
        "localization": user.localization,
    }
    
    # Step 3: Get recommended goals
    recommended_goals = GoalRecommendationEngine.get_recommended_goals(
        profile_vector, user.contribution_cluster
    )
    
    return GoalRecommendationResponse(goals=recommended_goals)


@app.post("/goals/select")
def select_goal(request: GoalSelectionRequest, db: Session = Depends(get_db)):
    """
    User selects a goal and provides monthly contribution capacity.
    
    Args:
        request: GoalSelectionRequest with user_id, goal_id, monthly_contribution_pct
        db: Database session
    
    Returns:
        Confirmation dict with selected goal and next step
    """
    
    # Validate goal exists
    if request.goal_id not in GOALS:
        raise HTTPException(status_code=400, detail=f"Unknown goal: {request.goal_id}")
    
    # Update user profile with selected goal and contribution
    user = db.query(UserProfile).filter(UserProfile.user_id == request.user_id).first()
    
    if not user:
        raise HTTPException(status_code=404, detail=f"User {request.user_id} not found")
    
    user.goal_selected = request.goal_id
    user.monthly_contribution = request.monthly_contribution_pct
    db.commit()
    
    return {
        "user_id": request.user_id,
        "goal_id": request.goal_id,
        "goal_name": GOALS[request.goal_id]["name"],
        "monthly_contribution_pct": request.monthly_contribution_pct,
        "status": "Goal selected. Ready for strategy recommendations.",
    }


# ============================================================================
# STRATEGY RECOMMENDATION ENDPOINTS
# ============================================================================

@app.get("/strategies/recommended/{user_id}", response_model=StrategyRecommendationResponse)
def recommend_strategies(user_id: str, db: Session = Depends(get_db)):
    """
    Get recommended strategies for user's selected goal.
    
    Algorithm:
    ----------
    1. Get user's profile and selected goal
    2. Call StrategyRecommendationEngine with goal + profile + contribution
    3. Filter strategies (hard constraints), score (soft factors), rank
    4. Save recommendation to database
    5. Return top 3 strategies with explanations
    
    Args:
        user_id: User identifier
        db: Database session
    
    Returns:
        StrategyRecommendationResponse with ranked strategy list
    """
    
    # Step 1: Get user
    user = db.query(UserProfile).filter(UserProfile.user_id == user_id).first()
    
    if not user or not user.goal_selected:
        raise HTTPException(
            status_code=400,
            detail="User not found or no goal selected"
        )
    
    # Step 2: Build profile vector
    profile_vector = {
        "profile_label": user.profile_label,
        "financial_readiness": user.financial_readiness,
        "risk_appetite": user.risk_appetite,
        "time_horizon": user.time_horizon,
        "income_stability": user.income_stability,
        "family_responsibility": user.family_responsibility,
        "entrepreneurial_spirit": user.entrepreneurial_spirit,
        "localization": user.localization,
    }
    
    # Step 3: Get strategy recommendations
    try:
        strategies = StrategyRecommendationEngine.recommend_strategies(
            user.goal_selected,
            profile_vector,
            user.monthly_contribution or 0.10,  # Default 10% if not set
            user.profile_preferences,
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    
    if not strategies:
        # Fallback: return beginner-friendly strategies
        strategies = [
            {
                "strategy_id": "balanced_multi_asset",
                "name": STRATEGIES["balanced_multi_asset"]["name"],
                "score": 75,
                "rank": 1,
            }
        ]
    
    # Step 4: Save recommendation to database
    recommendation = Recommendation(
        user_id=user_id,
        goal_id=user.goal_selected,
        recommended_strategies=strategies,
        recommendation_rationale={
            "profile_label": user.profile_label,
            "risk_appetite": user.risk_appetite,
            "time_horizon": user.time_horizon,
            "monthly_contribution_pct": user.monthly_contribution,
        },
    )
    db.add(recommendation)
    db.commit()
    
    # Step 5: Return response
    return StrategyRecommendationResponse(
        goal_id=user.goal_selected,
        strategies=strategies,
    )


# ============================================================================
# UTILITY ENDPOINTS
# ============================================================================

@app.get("/cards")
def list_swipe_cards():
    """List all available swipe cards for reference."""
    return {
        "cards": [
            {
                "id": card_id,
                "label": card_data["label"],
                "description": card_data["description"],
            }
            for card_id, card_data in SWIPE_CARDS.items()
        ]
    }


@app.get("/goals")
def list_goals():
    """List all available goals."""
    return {
        "goals": [
            {
                "id": goal_id,
                "name": goal_data["name"],
                "description": goal_data["description"],
            }
            for goal_id, goal_data in GOALS.items()
        ]
    }


@app.get("/health")
def health_check():
    """Health check endpoint."""
    return {
        "status": "ok",
        "timestamp": datetime.utcnow().isoformat(),
    }


@app.get("/products")
def list_products(limit: int = 100, db: Session = Depends(get_db)):
    """List imported products from database."""
    safe_limit = max(1, min(limit, 1000))
    rows = db.query(Product).order_by(Product.id.desc()).limit(safe_limit).all()
    return {
        "count": len(rows),
        "products": [
            {
                "id": row.id,
                "product_code": row.product_code,
                "name": row.name,
                "provider": row.provider,
                "category": row.category,
                "currency": row.currency,
                "risk_coefficient": row.risk_coefficient,
                "min_investment": row.min_investment,
                "expected_return": row.expected_return,
                "liquidity": row.liquidity,
                "horizon_months": row.horizon_months,
                "source_file": row.source_file,
            }
            for row in rows
        ],
    }


@app.post("/products/import")
def import_products(request: ProductImportRequest, db: Session = Depends(get_db)):
    """Import products from local DOCX table into products entity."""
    try:
        stats = import_products_from_docx(
            docx_path=request.file_path,
            db=db,
            truncate_existing=request.truncate_existing,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))

    return {
        "status": "ok",
        "file_path": request.file_path,
        "total_rows": stats.total_rows,
        "imported_rows": stats.imported_rows,
        "skipped_rows": stats.skipped_rows,
    }


@app.get("/invest-profile/questions")
def get_invest_profile_questions():
    """Return the InvestProfile questionnaire extracted from investprofile.html logic."""
    return {
        "count": len(QUESTIONNAIRE),
        "questions": QUESTIONNAIRE,
    }


@app.post("/products/proposal/invest-profile", response_model=InvestProfileProposalResponse)
def get_products_proposal_from_invest_profile(
    request: InvestProfileProposalRequest,
    db: Session = Depends(get_db),
):
    """Compute profile by InvestProfile answers and propose products from existing catalog."""
    normalized_answers = normalize_answers(request.answers)
    profile = compute_profile(normalized_answers)

    products = db.query(Product).all()
    proposals = propose_products(products, profile, limit=request.limit)
    portfolio = build_portfolio(proposals, profile)

    return InvestProfileProposalResponse(
        profile={
            "total_score": profile.total_score,
            "investor_type": profile.investor_type,
            "axis_pct": profile.axis_pct,
            "horizon_months_target": profile.horizon_months_target,
            "capital_available_now": profile.capital_available_now,
            "requires_high_liquidity": profile.requires_high_liquidity,
            "prefers_global_currency": profile.prefers_global_currency,
            "answers": normalized_answers,
        },
        products=proposals,
        portfolio=portfolio,
    )


# ============================================================================
# ERROR HANDLERS
# ============================================================================

@app.exception_handler(ValueError)
async def value_error_handler(request, exc):
    """Handle ValueError exceptions."""
    return {"detail": str(exc)}


if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        app,
        host=config.HOST,
        port=config.PORT,
        reload=config.DEBUG,
    )
