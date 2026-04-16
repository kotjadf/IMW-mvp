# IWM Goal Assistant UX Flow

## 1. UX Objective

The UX must help a non-professional user move from vague intent to a clear first action without requiring financial vocabulary.

## 2. UX Structure

The assistant is implemented as a short guided flow with six steps.

1. Entry and promise
2. Swipe-based profile onboarding (4-6 metaphorical cards)
3. Life goal selection (from profile-informed suggestions)
4. Goal confirmation and realism check
5. Recommendation summary
6. Strategy result and next action

## 3. Step-by-Step Flow

### Step 1. Entry and promise

Goal of the screen:
Set expectation that the assistant helps the user choose a realistic investment goal.

Main message:
"Answer a few short questions and we will help you choose a realistic financial goal and suitable strategies."

Fields:
1. Start button
2. Optional sign-in prompt

Rules:
1. No finance jargon on the first screen.
2. Time expectation should be visible: about 2-3 minutes.

### Step 2. Swipe-based profile onboarding

Goal of the screen:
Build a profile vector through visual, metaphorical card selection without asking explicit demographic questions.

Card sequence:
User swipes through 4-6 metaphorical cards. Details and design guidance in [iwm-swipe-onboarding-design.md](c:/Users/df/Documents/VSCode/IWM_algo/docs/iwm-swipe-onboarding-design.md).

Core cards:
1. "Early explorer" (young, learning, early career, low risk capacity, growth-oriented)
2. "Steady builder" (mid-career, organized, growing, medium risk, balanced)
3. "Experienced guide" (senior, established, capital-conscious, low-medium risk)
4. "Active creator" (independent, unconventional, growth-focused, medium-high risk)
5. "Protective planner" (family-focused, safety-oriented, low risk, dependents matter)
6. "Ambitious grower" (high-ambition, risk-seeking, performance-focused, high risk)

Microcopy:
"Swipe to show us who you are. No right answers—just choose what resonates."

Rules:
1. User swipes left or right, with smooth animation and scale transition.
2. After 4-6 swipes, system computes profile automatically.
3. If swipe selections contain conflicting signals (e.g., both "protective planner" and "ambitious grower"), system asks one clarification question: "You picked both protective and growth-focused options. Which matters more to you right now?"
4. Mobile-optimized: large swipe targets, thumb-friendly.

Profile computed:
System produces a profile vector with dimensions:
- Financial readiness (Low/Medium/High)
- Risk appetite (Low/Medium/High)
- Time horizon (Short/Medium/Long)
- Income stability (Low/Medium/High)
- Family/Dependents (None/Partial/High)
- Entrepreneurial spirit (Low/Medium/High)
- Region/Localization (Urban/Mixed/Rural)

### Step 3. Profile confirmation

Goal of the screen:
Show the computed profile and allow the user to confirm or edit one dimension.

System displays:
"We think you are: [Profile label]"

Example:
"Steady Builder with Medium Risk and Family Responsibility
Age: 30-45 | Stable income | Family-focused | Urban-suburban | Organized but growth-minded"

Fields:
1. Profile summary text
2. Confirm button (primary)
3. Edit button (secondary)

Rules:
1. If user taps Edit, show a single-choice picker for the most important dimension (e.g., "Risk tolerance: Low / Medium / High")
2. After edit, recompute and re-confirm.
3. Confirm button advances to goal selection.

### Step 4. Life goal selection (profile-informed)

Goal of the screen:
User selects primary goal from a curated list based on their profile.

Suggested goal cards (filtered by profile):

If profile is "Early explorer":
1. Build a safety cushion
2. Save for a large purchase
3. Grow capital

If profile is "Steady builder":
1. Grow capital
2. Save for children education
3. Prepare for retirement

If profile is "Protective planner":
1. Save for children education
2. Build a safety cushion
3. Inflation protection

If profile is "Ambitious grower":
1. Aggressive growth
2. Portfolio diversification
3. Passive income

Support text:
"Based on your profile, here are the most relevant goals for you. Pick the one that matters most right now."

Rules:
1. Show 4-5 suggested goal cards in order of profile fit.
2. Add "Something else" option to allow custom goal selection.
3. If user selects goal that conflicts with profile (e.g., "Aggressive growth" for "Protective planner"), system shows confirmation: "You selected aggressive growth, but your profile suggests you prefer capital protection. Are you sure? This would mean accepting higher ups and downs."

### Step 5. Monthly contribution confirmation and realism check

Goal of the screen:
Confirm the monthly investment capacity derived from profile and goal.

Default suggestion:
Based on profile:
- "Early explorer" defaults to 2-5% of monthly income
- "Steady builder" defaults to around 10%
- "Ambitious grower" defaults to more than 10%

Question:
"Based on your profile, we suggest [amount or %] per month. Does this work for you?"

Options:
1. Yes, that works (confirm)
2. I can do less (adjust down)
3. I can do more (adjust up)

Realism check:
If the combination of goal + selected contribution + profile horizon looks unrealistic, system shows:

"With your planned monthly investment and timeframe, [goal] might be ambitious. A more realistic first step is [alternative goal]. Would you like to adjust?"

Rules:
1. Allow user to accept, adjust, or skip this warning.
2. If multiple warnings trigger, consolidate into one summary.
3. Keep tone supportive, not alarming.

### Step 6. Recommendation summary

Goal of the screen:
Confirm the full interpreted profile before showing strategy recommendations.

Summary blocks:
1. Your profile: [Profile label]
2. Your goal: [Selected goal with icon]
3. Your monthly budget: [$ or %]
4. Your time horizon: [Short/Medium/Long]

Support text:
"Let's find strategies that match this plan."

Rules:
1. Each block can be tapped to expand brief explanation.
2. User can go back to edit any choice.
3. Confirm button advances to strategy recommendations.

### Step 7. Strategy result and next action (output)

Goal of the screen:
Present the recommended strategy set and explain fit in profile-informed language.

Layout:
1. One primary strategy card (top priority)
2. Up to two alternative strategy cards
3. Explanation accordion for each (expandable)
4. CTA to view details or begin investment

Each strategy card shows:
1. Strategy name and category
2. Plain-language description of who it is for
3. Recommended time horizon
4. Risk description in words ("Lower volatility" vs "Strong fluctuations")
5. Suggested monthly contribution level
6. Why it was selected (referencing profile and goal)

Explanation template for each card:
"This strategy fits your [goal] because it supports regular investing around your [monthly budget] and matches your [risk tolerance] comfort level. As a [profile label], this approach balances [specific to profile] while achieving [goal-specific outcome]."

Example:
"This strategy fits your capital accumulation goal because it supports regular monthly investing around 10% of your income and matches your medium risk comfort. As a Steady Builder with family responsibility, this approach balances growth with stability while building long-term wealth for your family's future."

CTA:
"View full details" → opens strategy page
"Start investing" → begins investment flow

## 4. Fallback States

### 4.1 Conflicting swipe signals

Message pattern:
"You picked options that mix protective and growth-focused styles. Let's clarify: What matters more—avoiding big drops or seeking higher growth?"

Options:
1. Avoiding big drops (recalibrate to protective)
2. Higher growth (recalibrate to growth)

### 4.2 Unrealistic goal given profile

Message pattern:
"This goal may require a longer horizon or a larger monthly contribution. We selected a more realistic starting path: [Alternative goal]."

### 4.3 No matching strategy

Message pattern:
"There is no strategy on the platform that fully matches your current preferences. We can show you the closest options or help you adjust the goal parameters."

### 4.4 Low-confidence profile from minimal swipes

Message pattern:
"We need one more answer to avoid suggesting a strategy that does not fit you. [Ask clarifying question]"

## 5. Web and Mobile Adaptation

### Web

1. Use side-by-side comparison for recommended strategies.
2. Show expandable rationale blocks.
3. Allow quick back navigation between steps.

### Mobile

1. Use stacked cards and one-question focus per screen.
2. Use sticky summary chip for selected goal and contribution level.
3. Keep recommendation explanation collapsed by default.

## 6. Copy Rules

1. Replace "volatility" with "temporary ups and downs" or "market fluctuations".
2. Replace "asset allocation" with "how your investment is distributed" if needed.
3. Replace "liquidity" with "how quickly you may need your money".
4. Never imply certainty of result.
5. Reference the profile in strategy explanations: "As a [profile label], this strategy..."
6. Use the profile to personalize tone: protective planner copy is reassuring; ambitious grower copy is performance-focused.

## 7. Analytics Events

1. assistant_started
2. swipe_card_viewed (card_id)
3. swipe_card_selected (card_id, sequence_position)
4. profile_computed (profile_vector, conflicts_detected)
5. profile_confirmed (accepted_or_edited)
6. goal_selected (goal_id, aligned_with_profile)
7. goal_conflict_warning_shown (goal_id, profile_conflict_reason)
8. contribution_confirmed (amount, vs_profile_suggestion)
9. recommendation_viewed (strategy_ids_shown)
10. explanation_opened (strategy_id)
11. strategy_clicked (strategy_id, cta_type)
12. swipe_to_first_investment_funnel
