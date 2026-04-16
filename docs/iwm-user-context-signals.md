# IWM User Context Signals

## 1. Purpose

This document defines which signals from web and mobile versions may be used by the assistant and how they may influence recommendations.

## 2. Principle

Explicit user answers are primary. Technical and behavioral signals are secondary. They may improve presentation, localization, and confidence, but must not silently replace stated user preferences.

## 3. Signal Groups

### 3.1 Explicit user-provided signals

1. chosen goal
2. age band
3. occupation group
4. income range
5. chosen contribution share
6. horizon
7. drawdown comfort
8. liquidity need
9. prior investing experience

These signals can directly affect filtering and ranking.

### 3.2 Technical signals from web or mobile

1. interface language
2. region or country
3. time zone
4. device type
5. operating system
6. app vs browser usage

These signals may affect:

1. language of explanations;
2. currency defaults;
3. region availability of strategies;
4. layout density and interaction model.

These signals must not independently define risk tolerance or affordability.

### 3.3 Behavioral signals

1. traffic source;
2. repeat visits;
3. viewed strategy categories;
4. completion or drop-off stage;
5. taps or clicks on explanation blocks;
6. previous rejection of aggressive or conservative options.

These signals may affect:

1. whether to simplify or shorten the flow;
2. which examples to show first;
3. whether to surface more educational content;
4. small ranking adjustments among already suitable strategies.

These signals must not override a direct answer provided in the current session.

## 4. Allowed Use Cases

1. Use region to hide unavailable strategies.
2. Use device type to simplify mobile layouts.
3. Use previous explanation opens to decide whether to show more educational copy.
4. Use previous category views to choose the first educational example card.
5. Use language and locale for copy, currency, and examples.

## 5. Prohibited Use Cases

1. Inferring wealth level from device model alone.
2. Inferring risk appetite from region alone.
3. Recommending a high-risk strategy because the user previously viewed crypto pages without confirming risk comfort.
4. Hiding safer strategies because the model assumes the user prefers aggressive products.
5. Building a hidden score that the user cannot challenge or correct.

## 6. Transparency Rules

1. If region affects strategy availability, the interface should say so.
2. If the assistant needs one more answer because behavioral signals are insufficient, ask directly.
3. If strategy ordering uses previous interaction signals, the explanation must still center on explicit goal, budget, risk, and horizon.

## 7. Implementation Guidance

Recommended context usage order:

1. explicit answers;
2. platform constraints such as region availability;
3. behavioral simplification or ordering;
4. presentation-level personalization.

Recommended ranking impact limits:

1. explicit answers: full impact;
2. region availability: hard filter only when legally or operationally required;
3. behavioral signals: small score adjustment only;
4. device signals: no investment suitability impact.
