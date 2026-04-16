"""
Profile computation and management for swipe-based onboarding.

Implements the algorithm that converts swipe sequence into a user profile vector,
along with profile confirmation and conflict resolution.
"""

from typing import Dict, List, Tuple
from catalogs import SWIPE_CARDS
from config import PROFILE_DIMENSIONS


class ProfileComputationEngine:
    """
    Computes a user profile vector from a sequence of swipe card selections.
    
    Algorithm Overview:
    -------------------
    1. Each swipe card encodes certain profile attributes (defined in SWIPE_CARDS)
    2. We accumulate attributes from all selected cards into a vote vector
    3. Each attribute dimension is vote-aggregated (majority wins per dimension)
    4. Special handling for conflicting signals (e.g., both protective & ambitious)
    5. Output: 7-dimensional profile vector + human-readable profile label
    
    Profile Dimensions (7):
    - financial_readiness: Can user afford sophisticated products? (Low/Medium/High)
    - risk_appetite: Comfort with volatility? (Low/Medium/High)
    - time_horizon: Typical investment horizon? (Short/Medium/Long)
    - income_stability: Income predictability? (Low/Medium/High)
    - family_responsibility: Dependents/caregiving? (None/Partial/High)
    - entrepreneurial_spirit: Self-directed vs. conservative? (Low/Medium/High)
    - localization: Geographic/lifestyle anchoring? (Urban/Mixed/Rural)
    """
    
    def __init__(self):
        self.dimension_names = list(PROFILE_DIMENSIONS.keys())
    
    def compute_profile_from_swipes(self, card_ids: List[str]) -> Dict:
        """
        Main algorithm: compute profile vector from card selection sequence.
        
        Args:
            card_ids: List of card IDs selected by user in swipe order
                     Example: ["steady_builder", "active_creator", "urban_settler"]
        
        Returns:
            dict: {
                "profile_vector": {...},  # 7-dimensional output
                "profile_label": str,     # Human-readable profile label
                "contribution_cluster": str,  # "low", "medium", "high"
                "conflicts": [...],       # Any conflicting signals detected
                "confidence": float,      # Confidence 0-1 (1 = high confidence)
            }
        
        Algorithm Steps:
        ---------------
        1. Validate input (at least 3-4 cards for meaningful profile)
        2. Initialize dimension vote counters
        3. For each card:
           a. Look up card metadata from SWIPE_CARDS
           b. Extract profile_impact attributes
           c. Accumulate votes for each dimension
        4. Resolve votes:
           a. Majority wins per dimension
           b. If tied, use secondary heuristic
        5. Detect conflicts (e.g., high risk + family responsibility)
        6. Compute confidence score based on vote unanimity
        7. Assign human-readable profile label
        8. Infer contribution cluster (derived from risk_appetite + financial_readiness)
        """
        
        # Step 1: Validate input
        if not card_ids or len(card_ids) < 2:
            raise ValueError("Need at least 2 swipe selections to compute profile")
        
        # Step 2: Initialize vote counters for each dimension
        votes = {dimension: {} for dimension in self.dimension_names}
        valid_cards = []
        
        # Step 3: Accumulate votes from each card
        for card_id in card_ids:
            if card_id not in SWIPE_CARDS:
                continue  # Skip invalid cards
            
            card_data = SWIPE_CARDS[card_id]
            profile_impact = card_data.get("profile_impact", {})
            valid_cards.append(card_id)
            
            # Add votes for each dimension found in this card
            for dimension, value in profile_impact.items():
                if dimension not in votes:
                    continue  # Skip unknown dimensions
                
                votes[dimension][value] = votes[dimension].get(value, 0) + 1
        
        if len(valid_cards) < 2:
            raise ValueError(f"No valid swipe cards found in {card_ids}")
        
        # Step 4: Resolve votes to compute profile vector
        profile_vector = self._resolve_votes(votes)
        
        # Step 5: Detect conflicts
        conflicts = self._detect_conflicts(profile_vector)
        
        # Step 6: Compute confidence score
        confidence = self._compute_confidence(votes)
        
        # Step 7: Assign profile label
        profile_label = self._assign_profile_label(profile_vector)
        
        # Step 8: Infer contribution cluster
        contribution_cluster = self._infer_contribution_cluster(profile_vector)
        
        return {
            "profile_vector": profile_vector,
            "profile_label": profile_label,
            "contribution_cluster": contribution_cluster,
            "conflicts": conflicts,
            "confidence": confidence,
            "valid_cards": valid_cards,
        }
    
    def _resolve_votes(self, votes: Dict[str, Dict]) -> Dict[str, str]:
        """
        Resolve vote counts per dimension to a single winning value.
        
        Voting Logic:
        - Majority wins (most votes for a value)
        - Tie-break via secondary heuristic (e.g., prefer "Medium" for balance)
        - Return dimension -> value mapping
        """
        profile_vector = {}
        
        for dimension, vote_counts in votes.items():
            if not vote_counts:
                # No votes for this dimension; use default "Medium" or "None"
                if dimension == "family_responsibility":
                    profile_vector[dimension] = "None"
                else:
                    profile_vector[dimension] = "Medium"
                continue
            
            # Find highest vote count
            max_votes = max(vote_counts.values())
            winners = [val for val, count in vote_counts.items() if count == max_votes]
            
            if len(winners) == 1:
                # Clear winner
                profile_vector[dimension] = winners[0]
            else:
                # Tie-break: prefer "Medium" if available, else first in list
                if "Medium" in winners:
                    profile_vector[dimension] = "Medium"
                else:
                    profile_vector[dimension] = sorted(winners)[0]  # Alphabetical
        
        return profile_vector
    
    def _detect_conflicts(self, profile_vector: Dict[str, str]) -> List[str]:
        """
        Detect conflicting profile signals that might indicate user confusion.
        
        Conflicts:
        - High risk appetite but Low income stability (dangerous)
        - High risk appetite but High family responsibility (risky for dependents)
        - Low risk appetite but High entrepreneurial spirit (mismatch)
        
        Returns:
            List of conflict descriptions if any
        """
        conflicts = []
        
        # Conflict 1: High risk + Low income stability
        if (profile_vector.get("risk_appetite") == "High" and
            profile_vector.get("income_stability") == "Low"):
            conflicts.append(
                "high_risk_low_income: User wants high returns but income is unstable. "
                "May need clarification."
            )
        
        # Conflict 2: High risk + High family responsibility
        if (profile_vector.get("risk_appetite") == "High" and
            profile_vector.get("family_responsibility") == "High"):
            conflicts.append(
                "high_risk_high_responsibility: User wants growth but has dependents. "
                "May need risk recalibration."
            )
        
        # Conflict 3: Low risk + High entrepreneurial spirit
        if (profile_vector.get("risk_appetite") == "Low" and
            profile_vector.get("entrepreneurial_spirit") == "High"):
            conflicts.append(
                "low_risk_high_entrepreneurial: User is ambitious but risk-averse. "
                "Business goals may need discussion."
            )
        
        return conflicts
    
    def _compute_confidence(self, votes: Dict[str, Dict]) -> float:
        """
        Compute confidence score for the profile (0-1).
        
        Higher confidence when votes are unanimous or highest votes are high percentage.
        Lower confidence when many dimensions have tied/scattered votes.
        
        Formula:
        - For each dimension, compute concentration = max_votes / total_votes
        - Average concentration across dimensions
        - Result: 0.0 (low) to 1.0 (high confidence)
        """
        concentrations = []
        
        for dimension, vote_counts in votes.items():
            if not vote_counts:
                # No votes for this dimension counts as low confidence
                concentrations.append(0.5)
                continue
            
            total_votes = sum(vote_counts.values())
            max_votes = max(vote_counts.values())
            concentration = max_votes / total_votes
            concentrations.append(concentration)
        
        # Average concentration with floor at 0.5
        avg_concentration = sum(concentrations) / len(concentrations) if concentrations else 0.5
        avg_concentration = max(0.5, avg_concentration)  # Floor at 0.5
        
        return round(avg_concentration, 2)
    
    def _assign_profile_label(self, profile_vector: Dict[str, str]) -> str:
        """
        Assign a human-readable profile label based on profile vector.
        
        Heuristic matching to core profile personas:
        - "Steady Builder": medium risk, high stability, partial family responsibility
        - "Ambitious Grower": high risk, high readiness, low family responsibility
        - "Protective Planner": low risk, high family responsibility
        - "Experienced Guide": high readiness, low-medium risk, older/stability
        - "Active Creator": entrepreneurial, independent, medium-high risk
        - "Early Explorer": low readiness, medium risk, short horizon
        
        Falls back to descriptive label if exact match not found.
        """
        
        risk = profile_vector.get("risk_appetite", "Medium")
        readiness = profile_vector.get("financial_readiness", "Medium")
        family = profile_vector.get("family_responsibility", "None")
        spirit = profile_vector.get("entrepreneurial_spirit", "Low")
        stability = profile_vector.get("income_stability", "Medium")
        
        # Match core personas
        if risk == "Low" and family == "High":
            return "Protective Planner"
        
        if risk == "Medium" and readiness == "Medium" and family == "Partial":
            return "Steady Builder"
        
        if risk == "High" and readiness == "High" and family == "None":
            return "Ambitious Grower"
        
        if readiness == "High" and risk == "Low" and stability == "High":
            return "Experienced Guide"
        
        if spirit == "High" and readiness == "Medium" and risk == "Medium":
            return "Active Creator"
        
        if readiness == "Low" and risk == "Medium":
            return "Early Explorer"
        
        # Fallback: descriptive label
        return f"{readiness} Readiness, {risk} Risk"
    
    def _infer_contribution_cluster(self, profile_vector: Dict[str, str]) -> str:
        """
        Infer contribution cluster (low/medium/high) from profile dimensions.
        
        Heuristic:
        - Low cluster: Low readiness OR Low income stability
        - High cluster: High readiness AND high income stability
        - Medium: Everything else
        
        This is used as a guide but user can override in Step 5 (contribution confirmation).
        """
        readiness = profile_vector.get("financial_readiness", "Medium")
        income = profile_vector.get("income_stability", "Medium")
        risk = profile_vector.get("risk_appetite", "Medium")
        
        # Low cluster: insufficient affordability
        if readiness == "Low" or income == "Low":
            return "low"
        
        # High cluster: strong affordability
        if readiness == "High" and income == "High":
            return "high"
        
        # Medium: balanced profile
        return "medium"
    
    def resolve_conflict(self, profile_vector: Dict, conflict_dimension: str,
                        resolved_value: str) -> Dict:
        """
        Helper to resolve a detected conflict by adjusting one dimension.
        
        Args:
            profile_vector: Current profile dict
            conflict_dimension: Dimension to adjust (e.g., "risk_appetite")
            resolved_value: New value (e.g., "Low")
        
        Returns:
            Updated profile vector
        """
        updated_vector = profile_vector.copy()
        updated_vector[conflict_dimension] = resolved_value
        
        return updated_vector
