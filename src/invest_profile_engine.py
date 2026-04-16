"""InvestProfile questionnaire scoring and product proposal engine."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, Iterable, List, Optional, Tuple


QUESTIONNAIRE: List[Dict[str, Any]] = [
    {
        "id": "q1",
        "axis": "risk",
        "weight": 25,
        "key": True,
        "text": "Если портфель просядет на 20% — вы подождете восстановления и не продадите?",
    },
    {
        "id": "q2",
        "axis": "exp",
        "weight": 30,
        "key": True,
        "text": "Вы уже инвестировали раньше — в акции, фонды, облигации или недвижимость?",
    },
    {
        "id": "q3",
        "axis": "goal",
        "weight": 30,
        "key": True,
        "text": "Вы готовы вложить деньги на срок от 3 лет без возможности досрочного вывода?",
    },
    {
        "id": "q4",
        "axis": "size",
        "weight": 25,
        "key": True,
        "text": "Сумма, готовая к инвестированию прямо сейчас, превышает $5 000?",
    },
    {
        "id": "q5",
        "axis": "risk",
        "weight": 20,
        "key": False,
        "text": "У вас нет крупных кредитов или ипотеки, которые давят на бюджет?",
    },
    {
        "id": "q6",
        "axis": "liq",
        "weight": 30,
        "key": True,
        "text": "Вложенные деньги точно не понадобятся вам в ближайшие 12 месяцев?",
    },
    {
        "id": "q7",
        "axis": "exp",
        "weight": 25,
        "key": False,
        "text": "Вы понимаете понятия диверсификация, волатильность и купонный доход?",
    },
    {
        "id": "q8",
        "axis": "risk",
        "weight": 20,
        "key": False,
        "text": "Вы готовы временно потерять до 30% суммы ради высокой долгосрочной доходности?",
    },
    {
        "id": "q9",
        "axis": "goal",
        "weight": 20,
        "key": False,
        "text": "Ваша цель — рост капитала, а не регулярные выплаты?",
    },
    {
        "id": "q10",
        "axis": "size",
        "weight": 20,
        "key": False,
        "text": "Вы готовы регулярно пополнять инвестиции — хотя бы $100-200 в месяц?",
    },
    {
        "id": "q11",
        "axis": "liq",
        "weight": 25,
        "key": False,
        "text": "Для вас не критично продать актив в любой момент?",
    },
    {
        "id": "q12",
        "axis": "exp",
        "weight": 20,
        "key": False,
        "text": "Вы когда-либо теряли вложенные деньги и все равно продолжили инвестировать?",
    },
    {
        "id": "q13",
        "axis": "risk",
        "weight": 15,
        "key": False,
        "text": "Ваш основной доход стабилен и не зависит от рыночной конъюнктуры?",
    },
    {
        "id": "q14",
        "axis": "goal",
        "weight": 15,
        "key": False,
        "text": "Вы рассматриваете инвестиции в зарубежные активы и валюту (USD/EUR)?",
    },
    {
        "id": "q15",
        "axis": "size",
        "weight": 15,
        "key": False,
        "text": "У вас уже есть финансовая подушка отдельно от инвестиций?",
    },
]

AXES = ("risk", "exp", "goal", "liq", "size")


@dataclass
class ProfileResult:
    total_score: int
    investor_type: str
    axis_pct: Dict[str, int]
    horizon_months_target: int
    capital_available_now: float
    requires_high_liquidity: bool
    prefers_global_currency: bool


def parse_answer(value: Any) -> Optional[bool]:
    if isinstance(value, bool):
        return value

    if value is None:
        return None

    text = str(value).strip().lower()
    if text in {"yes", "y", "true", "1", "да"}:
        return True
    if text in {"no", "n", "false", "0", "нет"}:
        return False
    if text in {"skip", "none", "null", "", "-"}:
        return None

    raise ValueError(f"Unsupported answer value: {value}")


def normalize_answers(raw_answers: Dict[str, Any]) -> Dict[str, Optional[bool]]:
    normalized: Dict[str, Optional[bool]] = {}
    for question in QUESTIONNAIRE:
        qid = question["id"]
        normalized[qid] = parse_answer(raw_answers.get(qid))
    return normalized


def compute_profile(answers: Dict[str, Optional[bool]]) -> ProfileResult:
    max_by_axis = {axis: 0 for axis in AXES}
    score_by_axis = {axis: 0 for axis in AXES}

    for question in QUESTIONNAIRE:
        axis = question["axis"]
        weight = question["weight"]
        max_by_axis[axis] += weight
        if answers.get(question["id"]) is True:
            score_by_axis[axis] += weight

    axis_pct = {
        axis: round((score_by_axis[axis] / max_by_axis[axis]) * 100) if max_by_axis[axis] else 0
        for axis in AXES
    }

    total = round(
        axis_pct["risk"] * 0.30
        + axis_pct["exp"] * 0.20
        + axis_pct["goal"] * 0.25
        + axis_pct["liq"] * 0.15
        + axis_pct["size"] * 0.10
    )

    if total >= 70 and axis_pct["risk"] >= 60 and axis_pct["exp"] >= 50:
        investor_type = "Агрессивный"
    elif total >= 45:
        investor_type = "Умеренный"
    else:
        investor_type = "Консервативный"

    q3 = answers.get("q3") is True
    q6 = answers.get("q6") is True
    horizon_target = 60 if q3 else (24 if q6 else 12)

    capital_now = 5000.0 if answers.get("q4") is True else 1000.0
    requires_high_liquidity = not (answers.get("q6") is True and answers.get("q11") is True)
    prefers_global_currency = answers.get("q14") is True

    return ProfileResult(
        total_score=total,
        investor_type=investor_type,
        axis_pct=axis_pct,
        horizon_months_target=horizon_target,
        capital_available_now=capital_now,
        requires_high_liquidity=requires_high_liquidity,
        prefers_global_currency=prefers_global_currency,
    )


def propose_products(products: Iterable[Any], profile: ProfileResult, limit: int = 5) -> List[Dict[str, Any]]:
    products_list = list(products)
    if not products_list:
        return []

    known_risks = [float(p.risk_coefficient) for p in products_list if p.risk_coefficient is not None]
    max_risk = max(known_risks) if known_risks else 10.0
    max_risk = max(max_risk, 1.0)

    ranked: List[Tuple[float, Dict[str, Any]]] = []

    for product in products_list:
        risk_fit = _risk_fit(product.risk_coefficient, max_risk, profile.axis_pct["risk"] / 100.0)
        horizon_fit = _horizon_fit(product.horizon_months, profile.horizon_months_target)
        liquidity_fit = _liquidity_fit(product.liquidity, profile.requires_high_liquidity)
        size_fit = _size_fit(product.min_investment, profile.capital_available_now)
        currency_fit = _currency_fit(product.currency, profile.prefers_global_currency)
        experience_fit = _experience_fit(profile.axis_pct["exp"], product.risk_coefficient, max_risk)

        total_score = (
            risk_fit * 0.30
            + horizon_fit * 0.25
            + liquidity_fit * 0.15
            + size_fit * 0.15
            + currency_fit * 0.10
            + experience_fit * 0.05
        ) * 100.0

        reasons = _build_reasons(product, profile, risk_fit, horizon_fit, liquidity_fit, size_fit, currency_fit)

        ranked.append(
            (
                total_score,
                {
                    "product_id": product.id,
                    "product_code": product.product_code,
                    "name": product.name,
                    "provider": product.provider,
                    "category": product.category,
                    "currency": product.currency,
                    "risk_coefficient": product.risk_coefficient,
                    "min_investment": product.min_investment,
                    "liquidity": product.liquidity,
                    "horizon_months": product.horizon_months,
                    "fit_score": round(total_score, 1),
                    "reasons": reasons,
                },
            )
        )

    ranked.sort(key=lambda item: item[0], reverse=True)
    return [row for _, row in ranked[: max(1, min(limit, 20))]]


def build_portfolio(
    proposals: List[Dict[str, Any]],
    profile: ProfileResult,
    limit: int = 4,
) -> Dict[str, Any]:
    """Build a weighted portfolio from ranked proposals."""
    if not proposals:
        return {
            "positions": [],
            "total_allocation_pct": 0,
            "portfolio_rationale": "Нет доступных продуктов для формирования портфеля",
            "risk_profile_recommendations": _risk_profile_recommendations(profile),
        }

    selected = proposals[: max(1, min(limit, len(proposals), 8))]
    weighted = _allocate_weights(selected, profile.investor_type)

    positions = []
    running_total = 0
    for idx, item in enumerate(weighted):
        allocation = item["allocation_pct"]
        if idx == len(weighted) - 1:
            allocation = 100 - running_total
        running_total += allocation

        positions.append(
            {
                "product_id": item["product_id"],
                "name": item["name"],
                "provider": item.get("provider"),
                "category": item.get("category"),
                "fit_score": item.get("fit_score"),
                "allocation_pct": allocation,
                "reasons": item.get("reasons", []),
            }
        )

    return {
        "positions": positions,
        "total_allocation_pct": sum(pos["allocation_pct"] for pos in positions),
        "portfolio_rationale": _portfolio_rationale(profile, positions),
        "risk_profile_recommendations": _risk_profile_recommendations(profile),
    }


def _allocate_weights(proposals: List[Dict[str, Any]], investor_type: str) -> List[Dict[str, Any]]:
    base_by_type = {
        "Консервативный": [0.45, 0.30, 0.15, 0.10],
        "Умеренный": [0.40, 0.30, 0.20, 0.10],
        "Агрессивный": [0.35, 0.30, 0.20, 0.15],
    }
    curve = base_by_type.get(investor_type, base_by_type["Умеренный"])

    weighted: List[Dict[str, Any]] = []
    for idx, proposal in enumerate(proposals):
        factor = curve[idx] if idx < len(curve) else curve[-1] / (idx - len(curve) + 2)
        quality = max(float(proposal.get("fit_score", 50.0)), 1.0) / 100.0
        score = factor * quality
        weighted.append({**proposal, "_weight_score": score})

    total_score = sum(item["_weight_score"] for item in weighted) or 1.0
    for item in weighted:
        item["allocation_pct"] = round((item["_weight_score"] / total_score) * 100)
        item.pop("_weight_score", None)

    weighted.sort(key=lambda row: row.get("allocation_pct", 0), reverse=True)
    return weighted


def _portfolio_rationale(profile: ProfileResult, positions: List[Dict[str, Any]]) -> str:
    if not positions:
        return "Портфель не сформирован"

    top_categories = [pos.get("category") for pos in positions if pos.get("category")]
    category_hint = ", ".join(top_categories[:2]) if top_categories else "разные классы активов"

    return (
        f"Портфель собран под профиль '{profile.investor_type}' с горизонтом {profile.horizon_months_target} мес., "
        f"диверсифицирован по категориям ({category_hint}) и взвешен по fit_score продуктов."
    )


def _risk_profile_recommendations(profile: ProfileResult) -> List[str]:
    """Return practical portfolio guidance based on investor risk profile."""
    base = [
        f"Горизонт инвестирования: около {profile.horizon_months_target} месяцев.",
        "Ребалансируйте портфель не реже 1 раза в квартал.",
    ]

    by_type = {
        "Консервативный": [
            "Фокус на низкой волатильности и сохранении капитала.",
            "Держите большую долю защитных и кэш-подобных инструментов.",
            "Ограничивайте долю высокорисковых активов до минимума.",
        ],
        "Умеренный": [
            "Балансируйте между защитными и растущими инструментами.",
            "Поддерживайте умеренную долю акций и тематических стратегий.",
            "Следите за концентрацией: не более 30-35% в одной идее.",
        ],
        "Агрессивный": [
            "Допустима повышенная доля growth и high-risk инструментов.",
            "Фиксируйте прибыль по самым волатильным позициям поэтапно.",
            "Часть портфеля оставляйте в стабилизирующих активах для просадок.",
        ],
    }

    return by_type.get(profile.investor_type, by_type["Умеренный"]) + base


def _risk_fit(risk_value: Optional[float], max_risk: float, target: float) -> float:
    if risk_value is None:
        return 0.55
    normalized = max(0.0, min(float(risk_value) / max_risk, 1.0))
    return max(0.1, 1.0 - abs(normalized - target))


def _horizon_fit(product_horizon: Optional[int], target_months: int) -> float:
    if product_horizon is None:
        return 0.60
    if product_horizon <= target_months:
        return 1.0
    gap = product_horizon - target_months
    return max(0.25, 1.0 - (gap / max(target_months, 12)))


def _liquidity_fit(liquidity: Optional[str], high_liquidity_needed: bool) -> float:
    if not liquidity:
        return 0.65

    text = liquidity.lower()
    is_high = any(token in text for token in ["high", "выс", "daily", "instant", "быстр"])
    is_low = any(token in text for token in ["low", "низ", "lock", "замор"])

    if high_liquidity_needed:
        if is_high:
            return 1.0
        if is_low:
            return 0.30
        return 0.70

    if is_low:
        return 0.95
    if is_high:
        return 0.80
    return 0.92


def _size_fit(min_investment: Optional[float], capital_now: float) -> float:
    if min_investment is None:
        return 0.70
    if min_investment <= capital_now:
        return 1.0
    gap_ratio = (min_investment - capital_now) / max(capital_now, 1.0)
    return max(0.10, 1.0 - gap_ratio)


def _currency_fit(currency: Optional[str], prefers_global: bool) -> float:
    if not currency:
        return 0.70

    text = currency.upper()
    global_like = any(token in text for token in ["USD", "EUR"])

    if prefers_global:
        return 1.0 if global_like else 0.75
    return 0.65 if global_like else 1.0


def _experience_fit(exp_pct: int, risk_value: Optional[float], max_risk: float) -> float:
    target = exp_pct / 100.0
    if risk_value is None:
        return 0.60
    normalized = max(0.0, min(float(risk_value) / max_risk, 1.0))
    return max(0.30, 1.0 - abs(normalized - target))


def _build_reasons(
    product: Any,
    profile: ProfileResult,
    risk_fit: float,
    horizon_fit: float,
    liquidity_fit: float,
    size_fit: float,
    currency_fit: float,
) -> List[str]:
    reasons: List[str] = []

    if size_fit >= 0.95:
        reasons.append("Минимальный вход укладывается в ваш текущий бюджет")

    if horizon_fit >= 0.9:
        reasons.append("Горизонт продукта соответствует вашему сроку инвестиций")

    if liquidity_fit >= 0.9:
        reasons.append("Ликвидность инструмента соответствует вашей потребности")

    if currency_fit >= 0.95 and product.currency:
        reasons.append(f"Валютная экспозиция подходит вашему профилю ({product.currency})")

    if risk_fit >= 0.9:
        reasons.append("Риск продукта близок к вашему риск-профилю")

    if not reasons:
        reasons.append(f"Сбалансированное соответствие профилю {profile.investor_type.lower()} инвестора")

    return reasons[:3]
