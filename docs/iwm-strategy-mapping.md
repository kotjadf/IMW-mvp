# IWM Strategy Mapping

## 1. Objective

This document defines the universal strategy classes that the assistant can use before the real platform catalog is connected.

## 2. Universal Strategy Classes

| Strategy class | Example platform category | Typical use | Risk | Horizon | Liquidity | Beginner fit |
| --- | --- | --- | --- | --- | --- | --- |
| Conservative income strategy | Bond or low-volatility income funds | Preserve capital and moderate growth | Low | Short to medium | High | High |
| Balanced multi-asset strategy | Mixed funds and diversified model portfolios | Mainstream accumulation | Medium | Medium to long | Medium | High |
| Algorithmic diversified strategy | Algorithmic funds with controlled risk overlays | Structured long-term growth | Medium | Medium to long | Medium | Medium |
| Crypto balanced strategy | Diversified crypto exposure with risk limits | Higher growth with strong volatility | High | Long | Medium to low | Low to medium |
| Crypto aggressive strategy | Concentrated crypto and thematic growth | Aggressive upside seeking | Very high | Long | Low to medium | Low |
| Venture growth strategy | Venture or private market style exposure | Long-term capital growth | High | Long | Low | Low |
| Dividend or yield strategy | Income-oriented funds | Future passive income | Medium | Medium to long | Medium | Medium |
| Capital protection oriented strategy | Very conservative reserve-like instruments | Liquidity and capital protection | Low | Short | High | High |

## 3. Goal-to-Strategy Mapping

| Goal | Primary strategy classes | Secondary strategy classes | Avoid by default |
| --- | --- | --- | --- |
| Financial safety cushion | Capital protection oriented, conservative income | Balanced multi-asset | Venture growth, crypto aggressive |
| Large purchase | Conservative income, balanced multi-asset | Capital protection oriented | Venture growth, crypto aggressive |
| Inflation protection | Conservative income, balanced multi-asset, algorithmic diversified | Dividend or yield | Venture growth |
| Capital accumulation | Balanced multi-asset, algorithmic diversified | Dividend or yield, crypto balanced | Capital protection only |
| Passive income | Dividend or yield, balanced multi-asset | Conservative income | Crypto aggressive |
| Retirement reserve | Balanced multi-asset, conservative income, dividend or yield | Algorithmic diversified | Crypto aggressive |
| Children education | Balanced multi-asset, conservative income | Dividend or yield | Crypto aggressive, venture growth |
| Aggressive growth | Algorithmic diversified, crypto balanced, crypto aggressive, venture growth | Balanced multi-asset | Capital protection only |
| Portfolio diversification | Balanced multi-asset, algorithmic diversified, dividend or yield | Venture growth, crypto balanced | Capital protection only |

## 4. Affordability Rules

| Contribution cluster | Default allowed strategy classes |
| --- | --- |
| 2-5% | Capital protection oriented, conservative income, balanced multi-asset |
| Around 10% | Conservative income, balanced multi-asset, algorithmic diversified, dividend or yield |
| More than 10% | All previous classes plus crypto balanced, crypto aggressive, venture growth |

## 5. Suitability Rules

1. Crypto aggressive must only appear when the user has high drawdown tolerance and a long horizon.
2. Venture growth must only appear for users who accept low liquidity and long lock-up style behavior.
3. Capital protection oriented strategies must be ranked down when the goal is long-term growth and the user can tolerate moderate risk.
4. Beginner users should not see more than one complex strategy in the top 3 recommendations.

## 6. Explanation Mapping Rules

For each recommended strategy, the explanation generator should reference:

1. the selected goal;
2. the user's monthly contribution capacity;
3. the user's risk preference in plain language;
4. the time horizon;
5. one reason why a more aggressive or conservative option was not prioritized.

## 7. Minimum Data Contract for Real Strategies

When the real platform catalog is connected, every strategy record should provide:

1. id
2. display_name
3. fund_type
4. risk_level
5. min_horizon_months
6. liquidity_band
7. min_initial_amount
8. recommended_monthly_income_share_min
9. recommended_monthly_income_share_max
10. beginner_fit
11. region_availability
12. explanation_tags
