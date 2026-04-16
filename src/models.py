"""
Database models for IWM Goal Assistant MVP.

Defines SQLAlchemy ORM models for user profiles, swipe history, goals, 
and strategy recommendations.
"""

from datetime import datetime
from sqlalchemy import Column, Integer, String, Float, DateTime, Boolean, JSON, ForeignKey, Index
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship

Base = declarative_base()


class UserProfile(Base):
    """
    Stores user profile information and computed profile vector.
    
    Attributes:
        user_id: Unique user identifier
        profile_vector: JSON dict with all 7 profile dimensions
        contribution_cluster: One of 'low', 'medium', 'high' (inferred from swipes)
        swipe_sequence: Historical sequence of selected card IDs
        goal_suggested: Primary goal suggested by system
        goal_selected: Primary goal chosen by user
        monthly_contribution: User's monthly investment amount or percentage
        created_at: Profile creation timestamp
        updated_at: Last profile update timestamp
    """
    __tablename__ = "user_profiles"
    
    user_id = Column(String(255), primary_key=True, index=True)
    
    # Profile vector dimensions (7 dimensions as described in swipe design)
    financial_readiness = Column(String(20))  # 'Low', 'Medium', 'High'
    risk_appetite = Column(String(20))  # 'Low', 'Medium', 'High'
    time_horizon = Column(String(20))  # 'Short', 'Medium', 'Long'
    income_stability = Column(String(20))  # 'Low', 'Medium', 'High'
    family_responsibility = Column(String(20))  # 'None', 'Partial', 'High'
    entrepreneurial_spirit = Column(String(20))  # 'Low', 'Medium', 'High'
    localization = Column(String(20))  # 'Urban', 'Mixed', 'Rural'
    
    # Inferred attributes
    contribution_cluster = Column(String(20))  # 'low', 'medium', 'high'
    profile_label = Column(String(255))  # Human-readable label, e.g., "Steady Builder"
    
    # User inputs and choices
    swipe_sequence = Column(JSON, nullable=True)  # List of card IDs swiped
    profile_preferences = Column(JSON, nullable=True)  # ESG/industry exclusions and additional constraints
    goal_selected = Column(String(255), nullable=True)  # User's selected goal ID
    monthly_contribution = Column(Float, nullable=True)  # Monthly $ or % of income
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    # Relationships
    swipe_history = relationship("SwipeEvent", back_populates="user", cascade="all, delete-orphan")
    recommendations = relationship("Recommendation", back_populates="user", cascade="all, delete-orphan")


class SwipeEvent(Base):
    """
    Records each card swipe for audit trail and analytics.
    
    Attributes:
        user_id: Reference to user who swiped
        card_id: ID of the swipe card
        sequence_position: Position in the swipe sequence (1, 2, 3, ...)
        timestamp: When the swipe occurred
    """
    __tablename__ = "swipe_events"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(String(255), ForeignKey("user_profiles.user_id"), nullable=False, index=True)
    card_id = Column(String(100), nullable=False)
    sequence_position = Column(Integer, nullable=False)
    timestamp = Column(DateTime, default=datetime.utcnow, nullable=False)
    
    # Relationships
    user = relationship("UserProfile", back_populates="swipe_history")
    
    __table_args__ = (
        Index("idx_user_sequence", "user_id", "sequence_position"),
    )


class Goal(Base):
    """
    Financial goals reference table (catalog).
    
    Attributes:
        goal_id: Unique identifier
        name: Goal name (e.g., "Capital accumulation")
        description: Plain-language description
        typical_horizon_months_min: Minimum time horizon in months
        typical_horizon_months_max: Maximum time horizon in months
        typical_contribution_share_min: Minimum monthly contribution as % of income
        typical_contribution_share_max: Maximum monthly contribution as % of income
        risk_corridor: Typical risk level (Low, Medium, High)
        applicable_profiles: JSON list of profile types this goal suits
    """
    __tablename__ = "goals"
    
    goal_id = Column(String(100), primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    description = Column(String(1000), nullable=False)
    user_wording = Column(String(500), nullable=False)  # How user would phrase it
    
    typical_horizon_months_min = Column(Integer, nullable=False)
    typical_horizon_months_max = Column(Integer, nullable=False)
    typical_contribution_share_min = Column(Float, nullable=False)
    typical_contribution_share_max = Column(Float, nullable=False)
    
    risk_corridor = Column(String(20), nullable=False)  # 'Low', 'Low-Medium', 'Medium', etc.
    applicable_profiles = Column(JSON, nullable=False)  # List of profile labels
    
    notes = Column(String(500), nullable=True)


class Strategy(Base):
    """
    Investment strategies reference table (catalog).
    
    Attributes:
        strategy_id: Unique identifier
        name: Strategy name
        fund_type: Type of fund (Balanced, Crypto, Venture, etc.)
        risk_level: 1-5 scale
        min_horizon_months: Minimum required horizon
        liquidity_band: 'High', 'Medium', 'Low'
        min_initial_amount: Minimum entry amount in base currency
        recommended_monthly_income_share_min, max: Recommended % of income
        beginner_fit: Whether suitable for beginners
        suitability_constraints: JSON with profile/goal constraints
    """
    __tablename__ = "strategies"
    
    strategy_id = Column(String(100), primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    description = Column(String(1000), nullable=False)
    
    fund_type = Column(String(100), nullable=False)
    risk_level = Column(Integer, nullable=False)  # 1-5 scale
    
    min_horizon_months = Column(Integer, nullable=False)
    liquidity_band = Column(String(20), nullable=False)  # 'High', 'Medium', 'Low'
    min_initial_amount = Column(Float, nullable=False)
    
    recommended_monthly_income_share_min = Column(Float, nullable=False)
    recommended_monthly_income_share_max = Column(Float, nullable=False)
    
    expected_return_scenario = Column(String(500), nullable=True)
    volatility_level = Column(String(20), nullable=False)  # 'Low', 'Medium', 'High', 'Very High'
    beginner_fit = Column(Boolean, default=False)
    
    # Suitability constraints
    suitability_constraints = Column(JSON, nullable=True)  # { "min_risk_appetite": "Medium", ... }
    
    notes = Column(String(500), nullable=True)


class Recommendation(Base):
    """
    Stores strategy recommendations served to users.
    
    Attributes:
        recommendation_id: Unique identifier
        user_id: Reference to user
        goal_id: Selected goal
        recommended_strategies: JSON list of strategy IDs ranked by score
        recommendation_rationale: JSON with scoring breakdown
        accepted: Whether user accepted/acted on recommendation
        created_at: When recommendation was generated
    """
    __tablename__ = "recommendations"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(String(255), ForeignKey("user_profiles.user_id"), nullable=False, index=True)
    goal_id = Column(String(100), ForeignKey("goals.goal_id"), nullable=False, index=True)
    
    # Top 3-5 recommended strategies
    recommended_strategies = Column(JSON, nullable=False)  # List: [{"strategy_id": "...", "score": 0.89, "rank": 1}, ...]
    
    # Recommendation rationale for explainability
    recommendation_rationale = Column(JSON, nullable=False)  # Scoring breakdown
    
    # User engagement
    accepted = Column(Boolean, default=False, index=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    
    # Relationships
    user = relationship("UserProfile", back_populates="recommendations")
    
    __table_args__ = (
        Index("idx_user_goal", "user_id", "goal_id"),
    )


class Product(Base):
    """
    Fund product catalog row imported from external product tables.

    Attributes:
        product_code: External code/ticker if available
        name: Product display name
        provider: Fund/provider name
        category: Product category/class
        currency: Product base currency
        risk_coefficient: Normalized risk coefficient (if present)
        min_investment: Minimum entry amount
        expected_return: Optional expected return text/value from source
        liquidity: Liquidity band/description
        horizon_months: Recommended horizon in months
        source_file: Source filename used for import
        raw_payload: Original parsed row for traceability
    """
    __tablename__ = "products"

    id = Column(Integer, primary_key=True, index=True)
    product_code = Column(String(120), nullable=True, index=True)
    name = Column(String(255), nullable=False, index=True)
    provider = Column(String(255), nullable=True, index=True)
    category = Column(String(120), nullable=True)
    currency = Column(String(20), nullable=True)
    risk_coefficient = Column(Float, nullable=True, index=True)
    min_investment = Column(Float, nullable=True)
    expected_return = Column(String(120), nullable=True)
    liquidity = Column(String(80), nullable=True)
    horizon_months = Column(Integer, nullable=True)
    source_file = Column(String(255), nullable=True)
    raw_payload = Column(JSON, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    __table_args__ = (
        Index("idx_products_provider_name", "provider", "name"),
    )
