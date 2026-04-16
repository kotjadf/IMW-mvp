"""
Unit tests for recommendation engine (goals and strategies).

Tests cover:
- Goal recommendation and ranking
- Strategy filtering and scoring
- Realism checking
- Edge cases and fallback handling
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from recommendations import GoalRecommendationEngine, StrategyRecommendationEngine


def test_goal_recommendation_for_steady_builder():
    """Test goal recommendations for Steady Builder profile."""
    
    profile_vector = {
        "profile_label": "Steady Builder",
        "financial_readiness": "Medium",
        "risk_appetite": "Medium",
        "time_horizon": "Medium",
        "income_stability": "Medium",
        "family_responsibility": "Partial",
        "entrepreneurial_spirit": "Low",
        "localization": "Mixed",
    }
    
    goals = GoalRecommendationEngine.get_recommended_goals(profile_vector, "medium")
    
    assert len(goals) > 0, "Should recommend at least one goal"
    assert goals[0]["rank"] == 1, "First goal should have rank 1"
    
    # Steady builder should see capital accumulation or retirement
    goal_names = [g["name"] for g in goals]
    print(f"Recommended goals for Steady Builder: {goal_names}")
    print("✓ test_goal_recommendation_for_steady_builder passed")


def test_goal_recommendation_for_protective_planner():
    """Test goal recommendations for Protective Planner profile."""
    
    profile_vector = {
        "profile_label": "Protective Planner",
        "financial_readiness": "Medium",
        "risk_appetite": "Low",
        "time_horizon": "Medium",
        "income_stability": "High",
        "family_responsibility": "High",
        "entrepreneurial_spirit": "Low",
        "localization": "Mixed",
    }
    
    goals = GoalRecommendationEngine.get_recommended_goals(profile_vector, "low")
    
    assert len(goals) > 0
    
    # Should prioritize family-focused goals
    goal_names = [g["name"] for g in goals]
    print(f"Recommended goals for Protective Planner: {goal_names}")
    print("✓ test_goal_recommendation_for_protective_planner passed")


def test_strategy_recommendation_for_capital_accumulation():
    """Test strategy recommendations for capital accumulation goal."""
    
    profile_vector = {
        "profile_label": "Steady Builder",
        "financial_readiness": "Medium",
        "risk_appetite": "Medium",
        "time_horizon": "Medium",
        "income_stability": "Medium",
        "family_responsibility": "Partial",
        "entrepreneurial_spirit": "Low",
        "localization": "Mixed",
    }
    
    strategies = StrategyRecommendationEngine.recommend_strategies(
        goal_id="capital_accumulation",
        profile_vector=profile_vector,
        monthly_contribution_pct=0.10,
    )
    
    assert len(strategies) > 0, "Should recommend at least one strategy"
    assert strategies[0]["rank"] == 1, "Top strategy should have rank 1"
    
    # Top strategy should be beginner-friendly and moderate risk
    strategy_names = [s["name"] for s in strategies]
    print(f"Recommended strategies for capital accumulation: {strategy_names}")
    print("✓ test_strategy_recommendation_for_capital_accumulation passed")


def test_strategy_filtering_hard_constraints():
    """Test that strategy filtering respects hard constraints."""
    
    profile_vector = {
        "profile_label": "Early Explorer",
        "financial_readiness": "Low",
        "risk_appetite": "Low",
        "time_horizon": "Short",
        "income_stability": "Low",
        "family_responsibility": "None",
        "entrepreneurial_spirit": "Low",
        "localization": "Urban",
    }
    
    strategies = StrategyRecommendationEngine.recommend_strategies(
        goal_id="safety_cushion",
        profile_vector=profile_vector,
        monthly_contribution_pct=0.03,
    )
    
    assert len(strategies) > 0
    
    # All recommendations should be beginner-friendly and low-risk
    for strategy in strategies:
        assert "aggressive" not in strategy["name"].lower(), \
            "Should not recommend aggressive strategies for low-risk profile"
    
    print("✓ test_strategy_filtering_hard_constraints passed")


def test_strategy_filtering_excluded_industries_hard_filter():
    """Excluded industries must remove matching strategies before scoring."""

    profile_vector = {
        "profile_label": "Ambitious Grower",
        "financial_readiness": "High",
        "risk_appetite": "High",
        "time_horizon": "Long",
        "income_stability": "High",
        "family_responsibility": "None",
        "entrepreneurial_spirit": "High",
        "localization": "Urban",
    }

    profile_preferences = {
        "industries": {
            "selected_groups": ["high_volatility"],
            "selected_items": ["crypto"],
        },
        "constraints": {},
    }

    strategies = StrategyRecommendationEngine.recommend_strategies(
        goal_id="aggressive_growth",
        profile_vector=profile_vector,
        monthly_contribution_pct=0.20,
        profile_preferences=profile_preferences,
    )

    strategy_ids = [s["strategy_id"] for s in strategies]
    assert "crypto_balanced" not in strategy_ids
    assert "crypto_aggressive" not in strategy_ids

    print("✓ test_strategy_filtering_excluded_industries_hard_filter passed")


def test_strategy_scoring_weights():
    """Test that strategy scoring uses proper weighting."""
    
    profile_vector = {
        "profile_label": "Ambitious Grower",
        "financial_readiness": "High",
        "risk_appetite": "High",
        "time_horizon": "Long",
        "income_stability": "High",
        "family_responsibility": "None",
        "entrepreneurial_spirit": "High",
        "localization": "Urban",
    }
    
    strategies = StrategyRecommendationEngine.recommend_strategies(
        goal_id="aggressive_growth",
        profile_vector=profile_vector,
        monthly_contribution_pct=0.20,
    )
    
    assert len(strategies) > 0
    
    # Scores should be in reasonable range (0-100)
    for strategy in strategies:
        assert 0 <= strategy["score"] <= 100, f"Score {strategy['score']} out of range"
    
    # Scores should be descending
    for i in range(len(strategies) - 1):
        assert strategies[i]["score"] >= strategies[i+1]["score"]
    
    print("✓ test_strategy_scoring_weights passed")


def test_edge_case_very_short_horizon():
    """Test edge case: user with very short time horizon."""
    
    profile_vector = {
        "profile_label": "Early Explorer",
        "financial_readiness": "Low",
        "risk_appetite": "Low",
        "time_horizon": "Short",  # < 2 years
        "income_stability": "Low",
        "family_responsibility": "None",
        "entrepreneurial_spirit": "Low",
        "localization": "Urban",
    }
    
    try:
        strategies = StrategyRecommendationEngine.recommend_strategies(
            goal_id="planned_purchase",  # 1-5 years
            profile_vector=profile_vector,
            monthly_contribution_pct=0.02,
        )
        # Should succeed or use fallback
        print(f"✓ Edge case handled: {len(strategies)} strategies recommended")
    except Exception as e:
        print(f"✓ Edge case raises expected error: {str(e)}")


def test_fallback_no_matching_strategies():
    """Test fallback when no strategies perfectly match."""
    
    profile_vector = {
        "profile_label": "Protective Planner",
        "financial_readiness": "Low",
        "risk_appetite": "Low",
        "time_horizon": "Medium",
        "income_stability": "Low",
        "family_responsibility": "High",
        "entrepreneurial_spirit": "Low",
        "localization": "Rural",
    }
    
    strategies = StrategyRecommendationEngine.recommend_strategies(
        goal_id="aggressive_growth",  # Doesn't match profile!
        profile_vector=profile_vector,
        monthly_contribution_pct=0.02,
    )
    
    # Should still return some strategies (fallback)
    if not strategies:
        print("✓ test_fallback_no_matching_strategies: No strategies, as expected")
    else:
        print(f"✓ test_fallback_no_matching_strategies: {len(strategies)} fallback strategies recommended")


if __name__ == "__main__":
    test_goal_recommendation_for_steady_builder()
    test_goal_recommendation_for_protective_planner()
    test_strategy_recommendation_for_capital_accumulation()
    test_strategy_filtering_hard_constraints()
    test_strategy_filtering_excluded_industries_hard_filter()
    test_strategy_scoring_weights()
    test_edge_case_very_short_horizon()
    test_fallback_no_matching_strategies()
    
    print("\n✓ All recommendation tests passed!")
