import React, { useEffect, useState } from 'react'
import { goalApi, Goal } from '../services/api'

interface GoalsRecommendationProps {
  userId: string
  profile: any
  onGoalSelected: (goal: Goal) => void
  onBack: () => void
}

export default function GoalsRecommendation({
  userId,
  profile,
  onGoalSelected,
  onBack,
}: GoalsRecommendationProps) {
  const [goals, setGoals] = useState<Goal[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [submitting, setSubmitting] = useState(false)
  const [monthlyPct, setMonthlyPct] = useState(0.1)

  useEffect(() => {
    loadGoals()
  }, [userId])

  const loadGoals = async () => {
    try {
      setLoading(true)
      const goalsData = await goalApi.getRecommendedGoals(userId)
      setGoals(goalsData)
    } catch (err) {
      console.error('Ошибка загрузки целей:', err)
      setError('Не удалось загрузить цели')
    } finally {
      setLoading(false)
    }
  }

  const handleSelectGoal = async (goal: Goal) => {
    try {
      setSubmitting(true)
      await goalApi.selectGoal(userId, goal.goal_id, monthlyPct)
      onGoalSelected(goal)
    } catch (err: any) {
      console.error('Ошибка выбора цели:', err)
      setError(err.response?.data?.detail || 'Ошибка при выборе цели')
    } finally {
      setSubmitting(false)
    }
  }

  const getGoalIcon = (goalId: string): string => {
    const icons: Record<string, string> = {
      safety_cushion: '🛟',
      planned_purchase: '🛍️',
      inflation_protection: '🌡️',
      capital_accumulation: '📈',
      passive_income: '💰',
      retirement_reserve: '🏖️',
      children_education: '🎓',
      aggressive_growth: '🚀',
      diversification: '🎨',
    }
    return icons[goalId] || '🎯'
  }

  const getGoalColor = (rank?: number): string => {
    if (rank === 1) return 'from-yellow-400 to-yellow-500'
    if (rank === 2) return 'from-slate-300 to-slate-400'
    if (rank === 3) return 'from-orange-400 to-orange-500'
    return 'from-primary to-secondary'
  }

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="text-center">
          <div className="animate-spin w-12 h-12 border-4 border-primary border-t-transparent rounded-full mx-auto mb-4"></div>
          <p className="text-slate-600">Подбираем цели...</p>
        </div>
      </div>
    )
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-50 to-slate-100 py-8 px-4">
      <div className="max-w-2xl mx-auto">
        {/* Header */}
        <div className="mb-8">
          <button
            onClick={onBack}
            className="flex items-center space-x-2 text-primary font-semibold mb-4 hover:text-secondary transition-colors"
          >
            <span>←</span>
            <span>Назад</span>
          </button>
          <h1 className="text-3xl font-bold text-slate-900 mb-2">Ваши финансовые цели</h1>
          <p className="text-slate-600">
            На основе вашего профиля мы подобрали цели, которые вам подходят
          </p>
        </div>

        {error && (
          <div className="mb-6 p-4 bg-red-50 border border-red-200 rounded-lg">
            <p className="text-red-700 text-sm">{error}</p>
          </div>
        )}

        {/* Monthly contribution input */}
        <div className="bg-white rounded-2xl shadow-lg p-6 mb-8">
          <label className="block mb-4">
            <span className="text-sm font-semibold text-slate-900 mb-2 block">
              Сколько вы готовы инвестировать ежемесячно?
            </span>
            <div className="flex items-center space-x-4">
              <input
                type="range"
                min="0.02"
                max="0.5"
                step="0.01"
                value={monthlyPct}
                onChange={(e) => setMonthlyPct(parseFloat(e.target.value))}
                className="flex-1 h-2 bg-slate-200 rounded-lg appearance-none cursor-pointer"
              />
              <span className="text-lg font-bold text-primary min-w-20 text-right">
                {Math.round(monthlyPct * 100)}%
              </span>
            </div>
            <p className="text-xs text-slate-500 mt-2">
              Это примерно от вашего ежемесячного дохода
            </p>
          </label>
        </div>

        {/* Goals cards */}
        <div className="space-y-4 mb-8">
          {goals.slice(0, 5).map((goal) => (
            <div
              key={goal.goal_id}
              className="bg-white rounded-2xl shadow-lg overflow-hidden hover:shadow-xl transition-all"
            >
              <div className="p-6">
                <div className="flex items-start justify-between mb-4">
                  <div>
                    <div className="flex items-center space-x-3 mb-2">
                      <span className="text-3xl">{getGoalIcon(goal.goal_id)}</span>
                      <div>
                        <h3 className="text-lg font-bold text-slate-900">{goal.name}</h3>
                        {goal.rank && (
                          <div className={`inline-block text-xs font-bold text-white px-2 py-1 rounded bg-gradient-to-r ${getGoalColor(goal.rank)}`}>
                            {goal.rank === 1 ? '🏆 Топ-1' : goal.rank === 2 ? '🥈 Топ-2' : '🥉 Топ-3'}
                          </div>
                        )}
                      </div>
                    </div>
                  </div>
                  {goal.score && (
                    <div className="text-right">
                      <p className="text-2xl font-bold text-primary">{Math.round(goal.score * 100)}%</p>
                      <p className="text-xs text-slate-500">совместимость</p>
                    </div>
                  )}
                </div>

                {goal.description && (
                  <p className="text-slate-600 text-sm mb-4">{goal.description}</p>
                )}

                <button
                  onClick={() => handleSelectGoal(goal)}
                  disabled={submitting}
                  className="w-full bg-gradient-to-r from-primary to-secondary text-white font-bold py-3 px-4 rounded-lg hover:shadow-lg transition-all active:scale-95 disabled:opacity-50"
                >
                  {submitting ? 'Выбираем...' : 'Выбрать эту цель'}
                </button>
              </div>
            </div>
          ))}
        </div>

        {goals.length === 0 && (
          <div className="text-center py-12 bg-white rounded-2xl shadow-lg">
            <p className="text-slate-600 mb-4">По вашему профилю не найдено целей</p>
            <button
              onClick={onBack}
              className="text-primary font-semibold hover:text-secondary transition-colors"
            >
              Вернуться к профилю
            </button>
          </div>
        )}
      </div>
    </div>
  )
}
