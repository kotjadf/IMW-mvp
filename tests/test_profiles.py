"""
Unit tests for profile computation engine.

Tests cover:
- Profile vector computation from swipes
- Conflict detection
- Profile label assignment
- Contribution cluster inference
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from profiles import ProfileComputationEngine


def test_profile_computation_steady_builder():
    """Test profile computation for a Steady Builder persona."""
    
    engine = ProfileComputationEngine()
    card_ids = ["steady_builder", "urban_settler"]
    
    result = engine.compute_profile_from_swipes(card_ids)
    
    assert result["profile_label"] == "Steady Builder"
    assert result["contribution_cluster"] == "medium"
    assert result["profile_vector"]["risk_appetite"] == "Medium"
    assert len(result["conflicts"]) == 0
    print("✓ test_profile_computation_steady_builder passed")


def test_profile_computation_ambitious_grower():
    """Test profile computation for an Ambitious Grower persona."""
    
    engine = ProfileComputationEngine()
    card_ids = ["ambitious_grower"]
    
    result = engine.compute_profile_from_swipes(card_ids)
    
    assert result["profile_label"] == "Ambitious Grower"
    assert result["contribution_cluster"] == "high"
    assert result["profile_vector"]["risk_appetite"] == "High"
    assert result["confidence"] > 0.5
    print("✓ test_profile_computation_ambitious_grower passed")


def test_conflict_detection():
    """Test that the engine detects conflicting signals."""
    
    engine = ProfileComputationEngine()
    # Combine high risk (ambitious_grower) with high family responsibility (protective_planner)
    card_ids = ["ambitious_grower", "protective_planner"]
    
    result = engine.compute_profile_from_swipes(card_ids)
    
    # Should detect conflict
    assert len(result["conflicts"]) > 0
    print(f"✓ test_conflict_detection passed (conflicts detected: {result['conflicts']})")


def test_profile_label_assignment():
    """Test profile label assignment for various combinations."""
    
    engine = ProfileComputationEngine()
    
    # Test Early Explorer
    result = engine.compute_profile_from_swipes(["early_explorer"])
    assert result["profile_label"] == "Early Explorer"
    
    # Test Protective Planner
    result = engine.compute_profile_from_swipes(["protective_planner"])
    assert result["profile_label"] == "Protective Planner"
    
    print("✓ test_profile_label_assignment passed")


def test_minimum_swipes_required():
    """Test that insufficient swipes raise an error."""
    
    engine = ProfileComputationEngine()
    
    try:
        engine.compute_profile_from_swipes(["early_explorer"])  # Only 1 card
        assert False, "Should have raised ValueError"
    except ValueError as e:
        assert "at least 2" in str(e).lower() or "3-4" in str(e).lower()
        print("✓ test_minimum_swipes_required passed")


if __name__ == "__main__":
    test_profile_computation_steady_builder()
    test_profile_computation_ambitious_grower()
    test_conflict_detection()
    test_profile_label_assignment()
    test_minimum_swipes_required()
    
    print("\n✓ All profile tests passed!")
