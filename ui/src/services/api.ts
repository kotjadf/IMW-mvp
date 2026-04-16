import axios from 'axios'

const API_BASE = import.meta.env.VITE_API_URL || 'http://localhost:8000'

export const api = axios.create({
  baseURL: API_BASE,
  headers: {
    'Content-Type': 'application/json',
  },
})

export interface SwipeResponse {
  user_id: string
  profile_vector: Record<string, string>
  profile_label: string
  contribution_cluster: string
  conflicts: string[]
  confidence: number
}

export interface IndustryGroup {
  label: string
  items: Record<string, string>
}

export interface ProfilePreferences {
  industries: {
    selected_groups: string[]
    selected_items: string[]
  }
  constraints: {
    esg_importance: string
    income_preference: string
    tax_residency: string
    liquidity_days: number
    allow_leverage_derivatives: boolean
    max_drawdown_pct: number
  }
}

export interface Goal {
  goal_id: string
  name: string
  description?: string
  user_wording?: string
  score?: number
  rank?: number
}

export interface Strategy {
  strategy_id: string
  name: string
  description?: string
  score?: number
  rank?: number
  risk_level?: number
}

export interface SwipeCard {
  id: string
  label: string
  description: string
  emoji?: string
  encoded_attributes: Record<string, string>
}

// Swipe endpoints
export const swipeApi = {
  submitSwipes: async (userId: string, cardIds: string[]): Promise<SwipeResponse> => {
    const response = await api.post('/swipe', { user_id: userId, card_ids: cardIds })
    return response.data
  },

  getProfile: async (userId: string) => {
    const response = await api.get(`/profile/${userId}`)
    return response.data
  },

  getCards: async (): Promise<SwipeCard[]> => {
    const response = await api.get('/cards')
    return response.data.cards || []
  },
}

// Goal endpoints
export const goalApi = {
  getRecommendedGoals: async (userId: string): Promise<Goal[]> => {
    const response = await api.get(`/goals/recommended/${userId}`)
    return response.data.goals || []
  },

  getAllGoals: async (): Promise<Goal[]> => {
    const response = await api.get('/goals')
    return response.data.goals || []
  },

  selectGoal: async (userId: string, goalId: string, monthlyContributionPct: number) => {
    const response = await api.post('/goals/select', {
      user_id: userId,
      goal_id: goalId,
      monthly_contribution_pct: monthlyContributionPct,
    })
    return response.data
  },
}

export const profileApi = {
  getPreferenceCatalog: async (): Promise<Record<string, IndustryGroup>> => {
    const response = await api.get('/profile/preferences/catalog')
    return response.data.industry_groups || {}
  },

  getPreferences: async (userId: string): Promise<ProfilePreferences> => {
    const response = await api.get(`/profile/${userId}/preferences`)
    return response.data.profile_preferences
  },

  updatePreferences: async (userId: string, preferences: ProfilePreferences): Promise<ProfilePreferences> => {
    const response = await api.post(`/profile/${userId}/preferences`, preferences)
    return response.data.profile_preferences
  },
}

export interface InvestQuestion {
  id: string
  text: string
  axis: string
  weight: number
}

export interface PortfolioPosition {
  product_id: string
  name: string
  allocation_pct: number
  fit_score: number
  reasons: string[]
}

export interface InvestProfileResult {
  profile: {
    total_score: number
    investor_type: string
    axis_pct: Record<string, number>
    horizon_months_target: number
    capital_available_now: number
    requires_high_liquidity: boolean
    prefers_global_currency: boolean
  }
  products: Array<{
    product_id: string
    name: string
    fit_score: number
    reasons: string[]
  }>
  portfolio: {
    positions: PortfolioPosition[]
    total_allocation_pct: number
    portfolio_rationale: string
    risk_profile_recommendations: string[]
  }
}

export const investProfileApi = {
  getQuestions: async (): Promise<InvestQuestion[]> => {
    const response = await api.get('/invest-profile/questions')
    return response.data.questions || []
  },

  getProposal: async (answers: Record<string, boolean>, limit = 5): Promise<InvestProfileResult> => {
    const response = await api.post('/products/proposal/invest-profile', { answers, limit })
    return response.data
  },
}

// Strategy endpoints
export const strategyApi = {
  getRecommendedStrategies: async (userId: string): Promise<Strategy[]> => {
    const response = await api.get(`/strategies/recommended/${userId}`)
    return response.data.strategies || []
  },

  getAllStrategies: async () => {
    const response = await api.get('/strategies')
    return response.data.strategies || []
  },
}

// Health check
export const healthApi = {
  check: async () => {
    const response = await api.get('/health')
    return response.data
  },
}
