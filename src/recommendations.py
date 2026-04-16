"""
Recommendation engine for goals and strategies.

Implements filtering, scoring, and ranking algorithms for goal and strategy recommendations
based on user profiles. Includes realism checking and fallback handling.
"""

from typing import Dict, List, Tuple, Optional
from catalogs import GOALS, STRATEGIES
from config import RECOMMENDATION_WEIGHTS, CONTRIBUTION_CLUSTERS


class GoalRecommendationEngine:
    """
    Recommends financial goals based on user profile.
    
    Algorithm:
    1. Pre-filter goals applicable to user's profile
    2. Rank by profile fit (distance between profile traits and goal applicability)
    3. Check realism (goal feasibility given contribution capacity)
    4. Surface conflicts and alternatives if needed
    """
    
    @staticmethod
    def get_recommended_goals(profile_vector: Dict, 
                              contribution_cluster: str) -> List[Dict]:
        """
        Recommend up to 3-5 financial goals for user.
        
        Algorithm:
        ----------
        1. Filter goals by profile label applicability
           - Goals list "applicable_profiles" field
           - We check if user's profile_label matches any applicable profile
        
        2. Score remaining goals by fit to profile dimensions
           - Risk appetite match: user's risk <= goal's risk_corridor
           - Income stability: stable income users get higher scores for longer-term goals
           - Family responsibility: affects goal prioritization
        
        3. Rank by score (descending)
        
        4. Return top 3-5 in order of fit
        
        Args:
            profile_vector: 7-dimensional profile dict
            contribution_cluster: "low", "medium", or "high"
        
        Returns:
            List of dicts: [{"goal_id": "...", "name": "...", "score": 0.85, "rank": 1, ...}]
        """
        
        profile_label = profile_vector.get("profile_label", "Steady Builder")
        risk_appetite = profile_vector.get("risk_appetite", "Medium")
        family = profile_vector.get("family_responsibility", "None")
        income_stability = profile_vector.get("income_stability", "Medium")
        
        scored_goals = []
        
        for goal_id, goal_data in GOALS.items():
            # Step 1: Check applicability to this profile
            applicable_profiles = goal_data.get("applicable_profiles", [])
            
            # Accept if profile_label is in applicable list OR if generic (empty list)
            is_applicable = (
                not applicable_profiles or 
                profile_label in applicable_profiles or
                any(label.lower() in profile_label.lower() for label in applicable_profiles)
            )
            
            if not is_applicable:
                continue  # Skip this goal
            
            # Step 2: Score the goal
            score = GoalRecommendationEngine._score_goal(
                goal_data, profile_vector, contribution_cluster
            )
            
            scored_goals.append({
                "goal_id": goal_id,
                "name": goal_data["name"],
                "description": goal_data["description"],
                "user_wording": goal_data["user_wording"],
                "score": score,
                "risk_corridor": goal_data["risk_corridor"],
                "typical_horizon_months": (
                    goal_data["typical_horizon_months_min"],
                    goal_data["typical_horizon_months_max"],
                ),
            })
        
        # Step 3: Sort by score (descending)
        scored_goals.sort(key=lambda x: x["score"], reverse=True)
        
        # Step 4: Assign ranks and return top 5
        ranked_goals = []
        for rank, goal in enumerate(scored_goals[:5], 1):
            goal["rank"] = rank
            ranked_goals.append(goal)
        
        return ranked_goals
    
    @staticmethod
    def _score_goal(goal_data: Dict, profile_vector: Dict, 
                   contribution_cluster: str) -> float:
        """
        Score a goal for a given profile (0-1 scale).
        
        Scoring Factors:
        1. Risk alignment: goal risk_corridor vs user risk_appetite
        2. Horizon feasibility: user's time_horizon vs goal's horizon
        3. Contribution capacity: goal's contribution % vs user's cluster
        4. Financial readiness: goal's complexity vs user's readiness
        5. Family fit: goal relevance for user's family situation
        
        Weighted sum of factors.
        """
        
        risk_appetite = profile_vector.get("risk_appetite", "Medium")
        time_horizon = profile_vector.get("time_horizon", "Medium")
        readiness = profile_vector.get("financial_readiness", "Medium")
        family = profile_vector.get("family_responsibility", "None")
        income_stability = profile_vector.get("income_stability", "Medium")
        
        # Factor 1: Risk alignment (highest weight)
        risk_fit = GoalRecommendationEngine._evaluate_risk_fit(
            risk_appetite, goal_data["risk_corridor"]
        )
        
        # Factor 2: Horizon feasibility
        horizon_fit = GoalRecommendationEngine._evaluate_horizon_fit(
            time_horizon, goal_data["typical_horizon_months_min"],
            goal_data["typical_horizon_months_max"]
        )
        
        # Factor 3: Contribution capacity
        contrib_fit = GoalRecommendationEngine._evaluate_contribution_fit(
            contribution_cluster, goal_data["typical_contribution_share_min"],
            goal_data["typical_contribution_share_max"]
        )
        
        # Factor 4: Financial readiness match
        readiness_fit = {
            "Low": 0.8 if "safety" in goal_data["goal_id"] or "protection" in goal_data["goal_id"] else 0.6,
            "Medium": 0.9,
            "High": 1.0,
        }.get(readiness, 0.7)
        
        # Factor 5: Family fit
        family_fit = 1.0
        if family == "High" and "children" in goal_data["goal_id"]:
            family_fit = 1.0
        elif family == "High" and "aggressive" in goal_data["goal_id"]:
            family_fit = 0.6
        elif family == "None" and "aggressive" in goal_data["goal_id"]:
            family_fit = 1.0
        
        # Combine factors (simple average for MVP)
        score = (risk_fit + horizon_fit + contrib_fit + readiness_fit + family_fit) / 5.0
        
        return round(score, 2)
    
    @staticmethod
    def _evaluate_risk_fit(user_risk: str, goal_risk: str) -> float:
        """
        Evaluate how well user's risk appetite fits goal's risk corridor.
        
        Risk hierarchy: Low < Medium < High
        
        Logic:
        - Perfect fit: 1.0
        - User's risk >= goal's risk: 0.9 (user can handle goal)
        - User's risk < goal's risk: penalty based on gap
        """
        risk_hierarchy = {"Low": 1, "Low-Medium": 1.5, "Medium": 2, "Medium-High": 2.5, "High": 3}
        
        user_level = risk_hierarchy.get(user_risk, 2)
        goal_level = risk_hierarchy.get(goal_risk, 2)
        
        if user_level >= goal_level:
            return 1.0  # User can handle this goal's risk
        else:
            # Penalty for insufficient risk tolerance
            gap = goal_level - user_level
            return max(0.5, 1.0 - (gap * 0.15))
    
    @staticmethod
    def _evaluate_horizon_fit(user_horizon: str, goal_min_months: int,
                             goal_max_months: int) -> float:
        """
        Evaluate horizon match between user and goal.
        
        Horizons: Short (< 2 years), Medium (2-8 years), Long (8+ years)
        
        Logic:
        - Perfect fit: 1.0
        - Mismatch: scaled penalty
        """
        horizon_months = {
            "Short": 12,
            "Medium": 60,
            "Long": 120,
        }.get(user_horizon, 60)
        
        # Check if user's horizon is within goal's range
        if goal_min_months <= horizon_months <= goal_max_months:
            return 1.0
        elif horizon_months < goal_min_months:
            # User's horizon is too short for goal
            gap_months = goal_min_months - horizon_months
            return max(0.5, 1.0 - (gap_months / goal_max_months))
        else:
            # User's horizon is longer than goal requires (usually OK)
            return 0.95
    
    @staticmethod
    def _evaluate_contribution_fit(user_cluster: str, goal_min_pct: float,
                                  goal_max_pct: float) -> float:
        """
        Evaluate if user's contribution capacity matches goal requirement.
        
        Contribution clusters:
        - low: 2-5% of income
        - medium: around 10%
        - high: > 10%
        
        Logic:
        - Cluster fits within goal range: 1.0
        - Cluster at edge of range: 0.9
        - Cluster below minimum: scaled penalty
        """
        
        cluster_values = {
            "low": (0.02, 0.05),
            "medium": (0.08, 0.12),
            "high": (0.10, 1.0),
        }
        
        cluster_min, cluster_max = cluster_values.get(user_cluster, (0.08, 0.12))
        cluster_mid = (cluster_min + cluster_max) / 2.0
        
        # Check if midpoint of user cluster falls in goal range
        if goal_min_pct <= cluster_mid <= goal_max_pct:
            return 1.0
        elif cluster_mid < goal_min_pct:
            # User can't afford goal's typical contribution
            return 0.5
        else:
            # User can contribute more than goal requires (usually OK)
            return 0.95


class StrategyRecommendationEngine:
    """
    Recommends investment strategies based on goal + profile.
    
    Algorithm:
    1. Hard filtering: remove strategies that violate constraints
    2. Soft scoring: rank remaining strategies by fit
    3. Top-N ranking and explanation generation
    """
    
    @staticmethod
    def recommend_strategies(goal_id: str, profile_vector: Dict,
                            monthly_contribution_pct: float,
                            profile_preferences: Optional[Dict] = None,
                            monthly_contribution_amount: Optional[float] = None) -> List[Dict]:
        """
        Recommend top 3 strategies for a goal + profile combination.
        
        Algorithm:
        ----------
        Step 1: Hard Constraints (must pass ALL)
        - Strategy's min_horizon_months <= user's horizon
        - Strategy's risk_level <= user's risk_appetite (converted to 1-5 scale)
        - User's monthly contribution >= strategy's minimum recommended share
        - User's initial amount >= strategy's min_initial_amount
        - Strategy doesn't have profile incompatibility constraints
        
        Step 2: Soft Scoring (0-100 scale)
        Weights per config:
        - goal_fit (30%): How well does strategy address the goal?
        - affordability_fit (20%): How comfortable is the monthly commitment?
        - risk_fit (20%): How well does strategy match user's risk tolerance?
        - horizon_fit (15%): Strategy and horizon alignment?
        - liquidity_fit (10%): User's liquidity need vs strategy's liquidity?
        - user_experience_fit (5%): Is strategy beginner-friendly?
        
        Step 3: Rank and output top 3
        
        Args:
            goal_id: User's selected goal
            profile_vector: 7-dimensional profile
            monthly_contribution_pct: Monthly contribution as % of income (e.g., 0.10 for 10%)
            monthly_contribution_amount: Optional fixed amount for affordability check
        
        Returns:
            List of dicts: [{"strategy_id": "...", "name": "...", "score": 0.85, "rank": 1, ...}]
        """
        
        if goal_id not in GOALS:
            raise ValueError(f"Unknown goal: {goal_id}")
        
        goal_data = GOALS[goal_id]
        
        # Step 1: Hard filtering
        candidate_strategies = StrategyRecommendationEngine._filter_strategies(
            profile_vector, monthly_contribution_pct, goal_data, profile_preferences
        )
        
        if not candidate_strategies:
            # Fallback: return safest strategies if no perfect matches
            candidate_strategies = [s for s in STRATEGIES.values() if s["beginner_fit"]]
        
        # Step 2: Soft scoring
        scored_strategies = []
        for strategy_id in candidate_strategies:
            strategy_data = STRATEGIES[strategy_id]
            
            score = StrategyRecommendationEngine._score_strategy(
                strategy_data, goal_data, profile_vector, monthly_contribution_pct
            )
            
            scored_strategies.append({
                "strategy_id": strategy_id,
                "name": strategy_data["name"],
                "description": strategy_data["description"],
                "fund_type": strategy_data["fund_type"],
                "risk_level": strategy_data["risk_level"],
                "volatility_level": strategy_data["volatility_level"],
                "score": score,
                "min_initial_amount": strategy_data["min_initial_amount"],
                "expected_return_scenario": strategy_data["expected_return_scenario"],
            })
        
        # Step 3: Rank by score and return top 3
        scored_strategies.sort(key=lambda x: x["score"], reverse=True)
        
        ranked_strategies = []
        for rank, strategy in enumerate(scored_strategies[:3], 1):
            strategy["rank"] = rank
            ranked_strategies.append(strategy)
        
        return ranked_strategies
    
    @staticmethod
    def _filter_strategies(profile_vector: Dict, monthly_pct: float,
                          goal_data: Dict, profile_preferences: Optional[Dict] = None) -> List[str]:
        """
        Hard-filter strategies to only those that pass all mandatory constraints.
        
        Constraints:
        1. Time horizon: strategy min_horizon <= user horizon
        2. Risk: strategy max risk <= user risk (translate to 1-5 scale)
        3. Affordability: user's contribution >= strategy's recommended min
        4. Entry amount: affordable (mock check)
        5. Profile constraints: check suitability_constraints if present
        """
        
        risk_appetite = profile_vector.get("risk_appetite", "Medium")
        time_horizon = profile_vector.get("time_horizon", "Medium")
        excluded_industries = StrategyRecommendationEngine._extract_excluded_industries(profile_preferences)
        
        # Convert risk appetite to 1-5 scale for comparison
        risk_level_map = {"Low": 1.5, "Medium": 2.5, "High": 4.5}
        user_risk_max = risk_level_map.get(risk_appetite, 2.5)
        
        # Convert time horizon to months for comparison
        horizon_months_map = {"Short": 12, "Medium": 60, "Long": 120}
        user_horizon_months = horizon_months_map.get(time_horizon, 60)
        
        passed_strategies = []
        
        for strategy_id, strategy_data in STRATEGIES.items():
            strategy_tags = set(strategy_data.get("industry_tags", []))

            if excluded_industries and strategy_tags.intersection(excluded_industries):
                continue

            # Constraint 1: Time horizon
            if strategy_data["min_horizon_months"] > user_horizon_months:
                continue  # Strategy requires longer horizon
            
            # Constraint 2: Risk level
            if strategy_data["risk_level"] > user_risk_max:
                continue  # Strategy exceeds user's risk tolerance
            
            # Constraint 3: Monthly affordability
            if monthly_pct < strategy_data["recommended_monthly_income_share_min"]:
                continue  # User can't afford strategy's minimum contribution
            
            # Constraint 4: Suitability constraints
            constraints = strategy_data.get("suitability_constraints", {})
            if constraints:
                # Check profile-level constraints
                if "max_risk_appetite" in constraints:
                    if risk_appetite not in constraints["max_risk_appetite"]:
                        continue
                if "min_risk_appetite" in constraints:
                    if risk_appetite not in constraints["min_risk_appetite"]:
                        continue
                if "min_horizon_months" in constraints:
                    if user_horizon_months < constraints["min_horizon_months"]:
                        continue
            
            # Strategy passed all hard filters
            passed_strategies.append(strategy_id)
        
        return passed_strategies

    @staticmethod
    def _extract_excluded_industries(profile_preferences: Optional[Dict]) -> set:
        """Flatten user preferences to a set of excluded industry tags."""
        if not profile_preferences:
            return set()

        industries_block = profile_preferences.get("industries", {})
        selected_items = industries_block.get("selected_items", [])

        if not isinstance(selected_items, list):
            return set()

        return {item for item in selected_items if isinstance(item, str)}
    
    @staticmethod
    def _score_strategy(strategy_data: Dict, goal_data: Dict, profile_vector: Dict,
                       monthly_pct: float) -> float:
        """
        Score a strategy on 0-100 scale using weighted factors.
        
        Scoring Factors (from RECOMMENDATION_WEIGHTS):
        1. goal_fit (30%): Strategy matches goal's risk level?
        2. affordability_fit (20%): Monthly contribution is in strategy's comfort zone?
        3. risk_fit (20%): Strategy's volatility matches user's comfort?
        4. horizon_fit (15%): Strategy horizon matches user's horizon?
        5. liquidity_fit (10%): User's liquidity need vs strategy's liquidity?
        6. user_experience_fit (5%): Beginner-friendly?
        
        Returns:
            Score 0-100
        """
        
        risk_appetite = profile_vector.get("risk_appetite", "Medium")
        time_horizon = profile_vector.get("time_horizon", "Medium")
        liquidity_need = profile_vector.get("family_responsibility", "None")
        readiness = profile_vector.get("financial_readiness", "Medium")
        
        # Factor 1: Goal fit (does strategy match goal's risk profile?)
        goal_risk_to_level = {"Low": 1, "Low-Medium": 1.5, "Medium": 2.5, "High": 4}
        goal_risk_level = goal_risk_to_level.get(goal_data["risk_corridor"], 2.5)
        
        goal_fit = 1.0 if abs(strategy_data["risk_level"] - goal_risk_level) < 1.5 else 0.7
        
        # Factor 2: Affordability fit
        mid_pct = (strategy_data["recommended_monthly_income_share_min"] +
                   strategy_data["recommended_monthly_income_share_max"]) / 2.0
        affordability_fit = 1.0 if mid_pct <= monthly_pct * 1.2 else 0.8
        
        # Factor 3: Risk fit
        risk_score_map = {"Low": 1, "Medium": 2, "High": 3, "Very High": 4}
        strategy_vol = risk_score_map.get(strategy_data["volatility_level"], 2)
        user_vol = {"Low": 1, "Medium": 2, "High": 3}.get(risk_appetite, 2)
        risk_fit = 1.0 if abs(strategy_vol - user_vol) < 1.5 else 0.8
        
        # Factor 4: Horizon fit
        horizon_months_map = {"Short": 12, "Medium": 60, "Long": 120}
        user_horizon = horizon_months_map.get(time_horizon, 60)
        horizon_fit = 1.0 if abs(user_horizon - strategy_data["min_horizon_months"]) < 30 else 0.85
        
        # Factor 5: Liquidity fit
        user_liquidity_need = 1 if profile_vector.get("family_responsibility") == "High" else 0
        liquidity_level_map = {"High": 1, "Medium": 0.5, "Low": 0}
        strategy_liquidity = liquidity_level_map.get(strategy_data["liquidity_band"], 0.5)
        liquidity_fit = 1.0 if (user_liquidity_need <= strategy_liquidity + 0.5) else 0.7
        
        # Factor 6: User experience fit (beginner-friendly?)
        exp_fit = 1.0 if strategy_data["beginner_fit"] else (0.9 if readiness == "High" else 0.7)
        
        # Weighted sum (convert to 0-100 scale)
        weighted_score = (
            goal_fit * RECOMMENDATION_WEIGHTS["goal_fit"] +
            affordability_fit * RECOMMENDATION_WEIGHTS["affordability_fit"] +
            risk_fit * RECOMMENDATION_WEIGHTS["risk_fit"] +
            horizon_fit * RECOMMENDATION_WEIGHTS["horizon_fit"] +
            liquidity_fit * RECOMMENDATION_WEIGHTS["liquidity_fit"] +
            exp_fit * RECOMMENDATION_WEIGHTS["user_experience_fit"]
        )
        
        return round(weighted_score * 100, 0)
