# IWM Swipe-Based Onboarding Design

## 1. Concept

Instead of asking explicit questions like "What is your age?", "What is your gender?", the onboarding uses a visual card-swipe interface. Each card is a metaphorical icon illustration that encodes multiple attributes at once:

- age band
- lifestyle or role
- gender signal (without being invasive)
- region or urban/rural indicator
- financial responsibility level

The user swipes left/right through a sequence of cards, each time selecting the card that resonates with them most. The selection pattern creates an investor profile that seeds all downstream goal recommendations and strategy filtering.

## 2. Swipe Mechanic

1. User enters the assistant and sees: "Show us who you are" prompt.
2. The first card appears with an illustration and a subtle phrase.
3. User swipes left or right to move to next card.
4. After 4-6 swipes, the system has enough signal to build a profile.
5. The system shows: "We think you are..." summary and allows one edit / confirmation.

## 3. Card Set: First Generation (4-6 core cards)

Each card below shows: **Card ID | Visual theme | Card label | Encoded attributes | Profile impact**

---

### Card 1: "Early explorer"

**Visual**: Young person with a backpack, casual street style, looking at a smartphone map. Warm, approachable tone.

**Encoded attributes**:
- Age: 18-28
- Lifestyle: Active, learning, mobile, tech-native
- Gender signal: Neutral/inclusive
- Implied role: Student, fresh start career, or early freelancer
- Region indicator: Urban or city-adjacent
- Income stability: Low to medium
- Financial responsibility: Just starting

**Profile impact**:
- Primary risk tolerance: Medium (can accept ups and downs for growth)
- Primary goal cluster: Capital accumulation, emergency reserve, planned purchase
- Strategy recommendation bias: Simple, liquid, entry-level minimum
- Copy tone: Encouraging, educational

---

### Card 2: "Steady builder"

**Visual**: Mid-career person (30s-40s appearance), office casual style, holding documents or a briefcase, slight smile. Balanced, professional but approachable.

**Encoded attributes**:
- Age: 28-45
- Lifestyle: Stable, organized, growth-oriented
- Gender signal: Neutral/inclusive
- Implied role: Office worker, junior or mid-level management, structured employment
- Region indicator: Urban, suburban, or mixed
- Income stability: Medium to high
- Financial responsibility: Mortgage, family, or planning mode

**Profile impact**:
- Primary risk tolerance: Medium (values risk-adjusted return)
- Primary goal cluster: Capital accumulation, children education, retirement planning, diversification
- Strategy recommendation bias: Balanced risk, medium time horizon, regular contribution model
- Copy tone: Practical, goal-oriented, milestone-based

---

### Card 3: "Experienced guide"

**Visual**: Older person (50+) with confident posture, maybe holding a coffee or reading a report. Calm, experienced appearance.

**Encoded attributes**:
- Age: 45-65+
- Lifestyle: Established, planning, protective of capital
- Gender signal: Neutral/inclusive
- Implied role: Senior manager, business owner, or approaching retirement
- Region indicator: Any region (city/suburban balance)
- Income stability: High
- Financial responsibility: Significant savings, legacy, or retirement focus

**Profile impact**:
- Primary risk tolerance: Low to medium (capital preservation matters)
- Primary goal cluster: Retirement reserve, passive income, inflation protection, diversification
- Strategy recommendation bias: Lower volatility, liquidity preference, income-focused products
- Copy tone: Sophisticated, risk-transparent, income-and-preservation focused

---

### Card 4: "Active creator"

**Visual**: Person in creative/casual attire (artist, freelancer, entrepreneur appearance), maybe with art tools, laptop, or startup vibe. Energy and independence suggested.

**Encoded attributes**:
- Age: 25-50 (wide range, lifestyle-driven not age-driven)
- Lifestyle: Independent, unconventional path, flexible income, creative
- Gender signal: Neutral/inclusive
- Implied role: Freelancer, entrepreneur, creative professional, gig economy
- Region indicator: Urban centers, often globally connected
- Income stability: Medium to high but irregular
- Financial responsibility: Self-directed, potentially variable

**Profile impact**:
- Primary risk tolerance: Medium to high (can tolerate volatility for growth upside)
- Primary goal cluster: Capital accumulation, passive income, growth, flexibility for sabbaticals
- Strategy recommendation bias: Moderate liquidity preference, growth-oriented but allow medium horizon
- Copy tone: Independent, flexible, non-conventional paths welcomed

---

### Card 5: "Protective planner"

**Visual**: Person with family imagery (could be subtle—holding a child, or family silhouette in background), organized appearance, planning-mode gesture. Safety-focused, caring demeanor.

**Encoded attributes**:
- Age: 30-60 (wide range)
- Lifestyle: Family-focused, responsibility-heavy
- Gender signal: Neutral/inclusive (family role, not gender role)
- Implied role: Parent, caregiver, dependent support
- Region indicator: Suburban, family-oriented areas
- Income stability: Stable, sufficient for family needs
- Financial responsibility: Very high (family education, future security)

**Profile impact**:
- Primary risk tolerance: Low (capital preservation for dependents)
- Primary goal cluster: Children education, emergency reserve, retirement, inflation protection, family security
- Strategy recommendation bias: Conservative, child-specific or education-focused products, high liquidity for emergencies
- Copy tone: Protective, responsible, family-first language

---

### Card 6: "Ambitious grower"

**Visual**: Person with upward trajectory imagery (climbing, rocket, ascending curve metaphor), dynamic energy, bold colors. Growth-focused, confident.

**Encoded attributes**:
- Age: 25-55 (wide range, mindset-driven)
- Lifestyle: High-ambition, risk-seeking, growth-hungry
- Gender signal: Neutral/inclusive
- Implied role: High earner, business owner, investor mindset already present
- Region indicator: Any region (usually urban)
- Income stability: High
- Financial responsibility: Capital is not a constraint; growth is the focus

**Profile impact**:
- Primary risk tolerance: High (actively seeks upside, accepts volatility)
- Primary goal cluster: Aggressive growth, diversification, passive income, wealth accumulation
- Strategy recommendation bias: Higher-risk products allowed, crypto, venture, algorithmic strategies welcome if horizon is long
- Copy tone: Ambitious, analytical, performance-focused

---

## 4. Extended Card Set (Additional cards for more nuanced profiling)

### Card 7: "Urban settler"

**Visual**: City skyline, apartment building, young urban professional in a coffee shop. Modern, connected.

**Encoded attributes**:
- Age: 20-45
- Lifestyle: City-centric, high cost of living, connected to urban opportunities
- Region: Urban center, likely metro area
- Income stability: Medium to high
- Financial responsibility: Housing costs likely high, leisure spending variable

**Profile impact**:
- Strategy recommendation bias: Liquidity may be higher (urban instability), rent/housing savings goals priority
- Goal emphasis: Large purchase (housing), urban-specific costs

---

### Card 8: "Coastal/Global"

**Visual**: Beach, palm trees, or global imagery (world map, airplane). Suggests lifestyle flexibility, possibly remote work, or region diversity.

**Encoded attributes**:
- Age: 25-50
- Lifestyle: Mobile, possibly global income, remote work
- Region: Coastal or globally distributed
- Income stability: Medium to high, possibly multi-currency
- Financial responsibility: Flexible, location-independent

**Profile impact**:
- Strategy recommendation bias: Multi-currency options valuable, global diversification preferred
- Goal emphasis: Flexible goals, international considerations

---

### Card 9: "Community anchor"

**Visual**: Small town, local business, community building, strong roots. Warm, community-focused.

**Encoded attributes**:
- Age: 35-70
- Lifestyle: Rooted, community-engaged, local economy focus
- Region: Small town, rural, or suburban
- Income stability: Stable, local tied
- Financial responsibility: Community and local family support often present

**Profile impact**:
- Strategy recommendation bias: Local currency preference, conservative bias, community-relevant goals (education, business support)
- Goal emphasis: Regional economic resilience, local stability

---

## 5. Swipe Pattern Logic

After the user swipes 4-6 times, the system aggregates the selections into a profile vector.

### 5.1 Profile Dimensions

| Dimension | Scale | Derived from | Impact |
| --- | --- | --- | --- |
| **Financial readiness** | Low / Medium / High | Card 1-6 primary selection (early explorer → ambitious grower) | Minimum investment amount, product complexity allowed |
| **Risk appetite** | Low / Medium / High | Selection of protective planner (low), steady builder (medium), ambitious grower (high) | Strategy filtering; product category priority |
| **Time horizon** | Short / Medium / Long | Combination of age band + lifestyle signals | Liquidity, volatility tolerance, goal horizon |
| **Income stability** | Low / Medium / High | Role and age signals | Monthly contribution capacity assumption |
| **Family/Dependents** | None / Partial / High | Protective planner emphasis, age bands with family signals | Goal priorities shift toward education, reserve, insurance themes |
| **Entrepreneurial spirit** | Low / Medium / High | Active creator or ambitious grower emphasis | Tolerance for alternative assets, growth focus vs. stability |
| **Localization** | Urban / Mixed / Rural | Extended cards 7-9 or region inference from other signals | Regional product availability, currency, complexity |

### 5.2 Profile Summary Template

After swiping, the system constructs:

```
Profile: "Steady Builder with Medium Risk Appetite and Family Responsibility"

Interpreted attributes:
- Age band: 30-45
- Income stability: Medium-High
- Primary motivation: Family security + wealth growth
- Risk comfort: Medium (willing to accept 10-15% short-term drops for long-term gains)
- Recommended monthly contribution: Around 10% of income
- Preferred time horizon: 5-10 years
- Family dependents impact: Yes, education and emergency reserve prioritized
- Region: Urban/suburban
- Lifestyle: Organized, growth-oriented but safety-conscious

Recommendation strategy:
- Primary goals to suggest: Children education, capital accumulation, retirement
- Strategy complexity: Medium (balanced funds, algorithmic diversified strategies allowed)
- Liquidity preference: Medium (can tolerate some lock-up but emergency access matters)
- Product categories to emphasize: Balanced multi-asset, dividend strategy, child education accounts
```

---

## 6. Goal Formation Based on Swipe Profile

Once a profile is built, the system pre-selects and prioritizes goal suggestions based on the profile vector.

### 6.1 Goal Recommendation Map

| Profile type | Primary goal suggestions | Secondary suggestions | Avoid for now |
| --- | --- | --- | --- |
| Early explorer | Emergency reserve, capital accumulation, planned purchase | Inflation protection, aggressive growth | Retirement, children education, passive income |
| Steady builder | Capital accumulation, children education, retirement reserve | Diversification, inflation protection | Crypto aggressive |
| Experienced guide | Retirement reserve, passive income, inflation protection | Diversification, capital accumulation | Aggressive growth |
| Active creator | Capital accumulation, passive income, growth | Diversification, flexibility fund | Long-lock venture |
| Protective planner | Children education, emergency reserve, inflation protection | Capital accumulation, retirement | Aggressive growth, crypto |
| Ambitious grower | Aggressive growth, diversification, passive income | Capital accumulation | Conservative capital protection only |

### 6.2 Goal Customization After Profile

While goal suggestions are pre-selected based on profile, the user still chooses their primary goal in Step 2 of the flow (from the suggested set, or custom if they disagree). If they choose a goal that conflicts with their profile, the system warns:

"This goal may not align with your profile. You indicated [protective planner] but aggressive growth requires higher risk tolerance. Would you like a different goal, or are you ready to adjust your risk comfort?"

---

## 7. Strategy Selection Based on Swipe Profile

The swipe profile directly informs strategy filtering and ranking.

### 7.1 Strategy Filter Rules by Profile

| Profile dimension | Hard filter | Soft preference |
| --- | --- | --- |
| **Risk appetite: Low** | Exclude crypto aggressive, venture growth | Prioritize conservative income, balanced multi-asset |
| **Risk appetite: High** | Allow all; exclude capital protection only | Prioritize algorithmic diversified, crypto balanced, aggressive growth |
| **Time horizon: Short** | Require liquidity level = high | Avoid venture, long-lock products |
| **Time horizon: Long** | Allow low liquidity | Crypto balanced and venture become viable |
| **Income stability: Low** | Require minimum entry < $100 | Prefer liquid strategies |
| **Family dependents: Yes** | Soft bias toward child-friendly accounts and education strategies | Reduce complexity of recommended product |
| **Entrepreneurial: High** | Allow alternative assets | Suggest growth and diversification focus |

### 7.2 Example: How a Swipe Profile Affects Strategy Sort

**User profile from swiping:**
- Selected: Steady builder + Active creator + Urban settler
- Computed profile: Age 30-40, independent income but stable, urban, medium-high risk appetite, family possible but not emphasized, growth-oriented but balanced

**Goal selected:** Capital accumulation

**Available matching strategies** (after hard filter):
1. Balanced multi-asset (fits goal + profile)
2. Algorithmic diversified (fits goal + profile, more sophisticated)
3. Conservative income (fits goal but ranks lower for risk appetite)
4. Dividend strategy (fits goal but less aggressive than appetite suggests)

**Recommended order:**
1. **Balanced multi-asset** (best fit for medium-risk + growth + urban flexibility)
2. **Algorithmic diversified** (appeals to growth appetite and independent mindset)
3. **Dividend strategy** (alternative if user wants income tilt)

**Explanation generated:**
"This strategy matches your capital accumulation goal and your comfort with regular monthly investing. It supports your growth mindset while keeping volatility manageable. As an independent professional, you'll appreciate the flexibility of a balanced approach."

---

## 8. UX Flow Modification: Swipe-First Onboarding

### Updated Step Sequence

1. **Swipe entry**: "Show us who you are" with card sequence
2. **Profile confirmation**: "We think you are..." + one-button edit if needed
3. **Life goal selection**: Suggested goal cards (pre-filtered by profile)
4. **Goal confirmation**: Summary of selected goal + profile fit check
5. **Monthly contribution**: "How much per month works for you?" with profile-informed default
6. **Risk and liquidity (if needed)**: Quick confirmation of risk comfort if goal conflicts
7. **Recommendation summary**: Goal + profile + strategies
8. **Strategy result**: Top 3 with explanations informed by swipe profile

---

## 9. Card Design Guidance

### Visual Style

1. **Illustration style**: Warm, inclusive, diverse representation (gender, age, ethnicity across all cards)
2. **Icon approach**: Each card has a central metaphorical image (not literal icons, but scene-based)
3. **Typography**: One label per card, max 3-4 words, large and readable on mobile
4. **Color coding**: Optional subtle color to aid visual scanning; use consistently across web and mobile
5. **Animation**: Smooth swipe transition, slight scale or fade
6. **Mobile-optimized**: Large swipe targets, thumb-friendly layout

### Accessibility

1. Each card should have a text alternative: "Early explorer: young person learning and mobile"
2. Text descriptions available if user prefers to skip swipe and answer directly
3. Screen-reader support for all card meanings

---

## 10. Fallback for Unclear Profiles

If a user swipes in a way that creates conflicting signals (e.g., "ambitious grower" + "protective planner"), the system should:

1. Display the conflicting profile interpretation
2. Ask: "We see you value both growth and security. Which matters more for your investment?"
3. Allow one dimension adjustment
4. Proceed with adjusted profile

---

## 11. Analytics and Validation

### 11.1 Tracking metrics

1. card_swipe_sequence: [card_id_1, card_id_2, card_id_3, ...]
2. profile_computed_attributes: { risk_appetite: "High", time_horizon: "Long", ... }
3. profile_conflict_resolved: boolean
4. goal_suggested_matched_selected: boolean
5. swipe_to_goal_selection_drop_off: %

### 11.2 A/B Testing Opportunity

1. Test swipe-based profiles vs. traditional questionnaire
2. Measure completion rates, confidence in recommendation, conversion to investment

---

## 12. Next Steps

1. Create 6 illustrated card templates with diverse representation
2. Build swipe animation prototype for web and mobile
3. Test card interpretability with user research
4. Map swipe sequences to real user segments from survey
5. Integrate profile vector into goal selection and strategy recommendation backend
