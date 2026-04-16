# IWM Goal Assistant

## 1. Purpose

IWM Goal Assistant is a module for web and mobile versions of the investment platform. It helps a non-professional user:

1. formulate a clear financial goal;
2. understand what monthly contribution is realistic;
3. receive 1 main recommendation and up to 2 additional strategy options from the strategies available on the platform;
4. understand why these strategies were selected.

The module must explain choices in plain language and avoid promising guaranteed returns.

## 2. Product Outcome

The MVP outcome is not to maximize theoretical return. The MVP outcome is to move the user from uncertainty to an actionable first step:

1. a realistic goal;
2. a feasible monthly contribution;
3. a short list of fitting strategies;
4. a clear explanation of fit, risk, and horizon.

## 3. Primary Audience

The product targets users without professional financial training.

### 3.1 Audience Segments

| Segment | Typical profile | Financial literacy | Income stability | Risk tolerance | Preferred explanation style |
| --- | --- | --- | --- | --- | --- |
| Students | Early career, low savings, irregular income | Low | Low to medium | Medium if amounts are small | Very simple, goal-based |
| Cashiers and frontline staff | Stable but limited income, high need for liquidity | Low | Medium | Low | Practical, conservative |
| Pensioners | Capital protection and predictability matter | Low to medium | Medium | Low | Calm, protective, no jargon |
| Junior managers | Want structured wealth building | Medium | Medium to high | Medium | Clear tradeoffs and examples |
| Middle managers | Interested in growth and diversification | Medium | High | Medium | Balanced explanation |
| Senior executives | Larger ticket size, broader objectives | Medium to high | High | Medium to high | Short analytical summary |

## 4. Investment Discipline Model

The recommendation engine must use the survey distribution as a hard product assumption for the first version.

| Monthly contribution behavior | Audience share | Product meaning |
| --- | --- | --- |
| 2-5% of monthly income | 35% | Require high affordability and high liquidity sensitivity |
| Around 10% of monthly income | 40% | Main target cluster for standard goal journeys |
| More than 10% of monthly income | 25% | Can consider longer horizon and more advanced strategies |

### 4.1 Product Rules by Contribution Cluster

| Cluster | Suggested goals | Strategy complexity | Liquidity requirement |
| --- | --- | --- | --- |
| 2-5% | Emergency reserve, inflation protection, planned purchase | Low | High |
| Around 10% | Wealth accumulation, education, retirement, balanced growth | Medium | Medium |
| More than 10% | Growth, diversification, passive income, aggressive growth | Medium to high | Medium to low |

## 5. Core Inputs

### 5.1 Primary Input Model: Swipe-Based Profile Onboarding

The MVP collects core attributes through a swipe interface rather than traditional questionnaires. The user swipes through 4-6 metaphorical cards, each encoding multiple attributes at once. This produces a profile vector that seeds goal recommendations and strategy filtering. Details are in [iwm-swipe-onboarding-design.md](c:/Users/df/Documents/VSCode/IWM_algo/docs/iwm-swipe-onboarding-design.md).

Profile attributes encoded in swipe selections:
1. age band
2. lifestyle / role / occupation
3. gender signal (implicit, not explicit)
4. geographic indicator (urban/rural/mixed)
5. financial readiness and risk appetite
6. income stability and family responsibility

### 5.2 Explicit Inputs After Profile

After swipe profile confirmation, the assistant asks:

1. clarify monthly contribution share if needed (default suggested by risk profile)
2. confirm or adjust time horizon
3. select primary goal from profile-informed suggestions
4. confirm comfort with drawdown and liquidity tradeoffs if goal conflicts with profile

### 5.3 Optional Inputs for Later Versions

1. existing portfolio details
2. specific target amounts
3. currency preferences if multi-regional
4. retirement age expectations

## 6. Supported Financial Goals

The assistant should offer the following popular goals by default:

1. Financial safety cushion
2. Large purchase
3. Inflation protection
4. Capital accumulation
5. Passive income
6. Retirement reserve
7. Children education
8. Aggressive growth
9. Portfolio diversification

Goal details are defined in [iwm-goal-taxonomy.md](c:/Users/df/Documents/VSCode/IWM_algo/docs/iwm-goal-taxonomy.md).

## 7. Strategy Model

Because the real platform catalog is not fixed yet, the module works with a normalized strategy model. Each platform strategy must expose these attributes:

1. strategy id;
2. strategy name;
3. fund type;
4. risk level from 1 to 5;
5. recommended horizon;
6. liquidity level;
7. minimum entry amount;
8. recommended regular contribution range as percent of income;
9. expected return scenario description;
10. volatility level;
11. beginner-friendliness flag;
12. suitability constraints.

Strategy mapping rules are defined in [iwm-strategy-mapping.md](c:/Users/df/Documents/VSCode/IWM_algo/docs/iwm-strategy-mapping.md).

## 8. Recommendation Logic

### 8.1 Overview

The assistant uses a transparent hybrid logic:

1. user completes swipe-based profile onboarding (4-6 cards)
2. system computes profile vector (risk appetite, time horizon, income stability, family responsibility, entrepreneurial spirit, region)
3. system suggests and user selects primary goal from profile-informed list
4. system checks goal realism given profile and contribution capacity
5. system filters out strategies that do not fit hard constraints (derived from profile and goal)
6. system scores the remaining strategies
7. system shows the top 3 recommendations with explanations that reference the profile

### 8.2 Hard Constraints

Strategies must be filtered out if one or more of these conditions fail:

1. horizon is shorter than the strategy minimum horizon;
2. user risk tolerance is lower than strategy risk level;
3. user needs higher liquidity than the strategy provides;
4. initial amount is below minimum entry amount;
5. monthly contribution share is lower than the strategy recommended regular contribution range;
6. strategy is marked unsuitable for the detected user segment.

### 8.3 Goal Realism Check

The module must check whether the requested goal is realistic for the stated horizon and contribution discipline.

If the goal is unrealistic, the system must not silently continue. It should:

1. explain that the current plan looks too ambitious;
2. offer one more realistic primary goal;
3. optionally offer up to two neighboring alternatives.

Example:

"With your planned contribution size and time horizon, a full retirement target is too ambitious for now. A more realistic first step is building an investment reserve and then moving to a longer-term retirement strategy."

### 8.4 Scoring Model

Each remaining strategy receives a score from 0 to 100.

Suggested MVP scoring weights:

| Factor | Weight |
| --- | --- |
| Goal fit | 30 |
| Affordability fit | 20 |
| Risk fit | 20 |
| Horizon fit | 15 |
| Liquidity fit | 10 |
| User experience fit | 5 |

Contextual signals from web or mobile must only adjust presentation and ranking softly. They must not outweigh explicit user answers.

## 9. Explanation Template

Each recommendation card must answer five questions:

1. Why this strategy fits your goal
2. What monthly contribution level makes sense
3. What risk the user should expect
4. What time horizon the strategy needs
5. Why more aggressive or more conservative options were not prioritized

### 9.1 Example Explanation

"This strategy fits your capital accumulation goal because it supports regular monthly investing around your selected budget level and does not require a large initial amount. It is more suitable than aggressive crypto strategies because you indicated moderate comfort with short-term losses."

## 10. Contextual Signals from Web and Mobile

The system may use browser, device, and behavior signals as auxiliary signals only.

Allowed signals and restrictions are defined in [iwm-user-context-signals.md](c:/Users/df/Documents/VSCode/IWM_algo/docs/iwm-user-context-signals.md).

## 11. UX Principles

1. Use metaphorical, visual card swipes instead of explicit demographic questions.
2. Use simple language instead of finance jargon.
3. Derive default monthly contribution share and risk tolerance from profile signal.
4. Default to one recommended goal and up to three strategy options.
5. Show tradeoffs, not only upside.
6. Explain uncertainty honestly.
7. Keep the first run under 3 minutes.
8. Style each recommendation explanation to reference the user's inferred profile for additional relevance.

UX flow details and swipe card designs are defined in [iwm-goal-assistant-ux-flow.md](c:/Users/df/Documents/VSCode/IWM_algo/docs/iwm-goal-assistant-ux-flow.md) and [iwm-swipe-onboarding-design.md](c:/Users/df/Documents/VSCode/IWM_algo/docs/iwm-swipe-onboarding-design.md).

## 12. Guardrails

1. Do not promise guaranteed returns.
2. Do not infer sensitive financial status from technical signals alone.
3. Do not recommend aggressive strategies to conservative users just because a high-return goal was selected.
4. If no strategy matches, return a neutral fallback with next best actions.
5. Always disclose when recommendations use region or device context for localization or simplification.

## 13. Success Metrics

### 13.1 Product Metrics

1. completion rate of the assistant;
2. share of users who accept a recommended goal;
3. share of users who open a recommended strategy;
4. share of users who start an investment journey after recommendation.

### 13.2 Quality Metrics

1. recommendation explanation open rate;
2. fallback rate because no strategy matched;
3. mismatch rate where users reject the recommendation and select a much different risk category;
4. complaint rate about unclear or misleading explanations.
