"""Unit tests for InvestProfile questionnaire to product proposal mapping."""

import sys
import os
from types import SimpleNamespace

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from invest_profile_engine import normalize_answers, compute_profile, propose_products, build_portfolio


def test_compute_profile_aggressive_candidate():
    answers = normalize_answers({
        "q1": "yes",
        "q2": "yes",
        "q3": "yes",
        "q4": "yes",
        "q5": "yes",
        "q6": "yes",
        "q7": "yes",
        "q8": "yes",
        "q9": "yes",
        "q10": "yes",
        "q11": "yes",
        "q12": "yes",
        "q13": "yes",
        "q14": "yes",
        "q15": "yes",
    })

    profile = compute_profile(answers)

    assert profile.total_score >= 70
    assert profile.investor_type == "Агрессивный"
    assert profile.horizon_months_target == 60
    assert profile.prefers_global_currency is True


def test_propose_products_uses_existing_rows():
    answers = normalize_answers({
        "q1": "yes",
        "q2": "yes",
        "q3": "yes",
        "q4": "yes",
        "q6": "yes",
        "q11": "yes",
        "q14": "yes",
    })
    profile = compute_profile(answers)

    products = [
        SimpleNamespace(
            id=1,
            product_code="AAA",
            name="USD Growth ETF",
            provider="Provider A",
            category="ETF",
            currency="USD",
            risk_coefficient=7.0,
            min_investment=500.0,
            liquidity="High",
            horizon_months=36,
        ),
        SimpleNamespace(
            id=2,
            product_code="BBB",
            name="Local Bond Fund",
            provider="Provider B",
            category="Bond",
            currency="KZT",
            risk_coefficient=2.0,
            min_investment=100.0,
            liquidity="High",
            horizon_months=12,
        ),
    ]

    proposals = propose_products(products, profile, limit=2)

    assert len(proposals) == 2
    assert proposals[0]["fit_score"] >= proposals[1]["fit_score"]
    assert "name" in proposals[0]
    assert proposals[0]["reasons"]


def test_build_portfolio_allocations_sum_to_100():
    answers = normalize_answers({
        "q1": "no",
        "q2": "yes",
        "q3": "yes",
        "q4": "no",
        "q6": "no",
    })
    profile = compute_profile(answers)

    products = [
        SimpleNamespace(
            id=1,
            product_code="A",
            name="Product A",
            provider="P1",
            category="Bond",
            currency="KZT",
            risk_coefficient=2.0,
            min_investment=100.0,
            liquidity="High",
            horizon_months=12,
        ),
        SimpleNamespace(
            id=2,
            product_code="B",
            name="Product B",
            provider="P2",
            category="ETF",
            currency="USD",
            risk_coefficient=6.0,
            min_investment=500.0,
            liquidity="Medium",
            horizon_months=36,
        ),
        SimpleNamespace(
            id=3,
            product_code="C",
            name="Product C",
            provider="P3",
            category="Money Market",
            currency="KZT",
            risk_coefficient=1.0,
            min_investment=50.0,
            liquidity="High",
            horizon_months=6,
        ),
    ]

    proposals = propose_products(products, profile, limit=3)
    portfolio = build_portfolio(proposals, profile, limit=3)

    assert portfolio["positions"]
    assert portfolio["total_allocation_pct"] == 100
