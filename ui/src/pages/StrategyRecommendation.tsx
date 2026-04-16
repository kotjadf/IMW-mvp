import React, { useEffect, useState } from 'react'
import { strategyApi, Strategy } from '../services/api'

interface StrategyRecommendationProps {
  userId: string
  profile: any
  selectedGoal: any
  onComplete: () => void
  onBack: () => void
}

export default function StrategyRecommendation({
  userId,
  profile,
  selectedGoal,
  onComplete,
  onBack,
}: StrategyRecommendationProps) {
  const [strategies, setStrategies] = useState<Strategy[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    loadStrategies()
  }, [userId])

  const loadStrategies = async () => {
    try {
      setLoading(true)
      const strategiesData = await strategyApi.getRecommendedStrategies(userId)
      setStrategies(strategiesData)
    } catch (err) {
      console.error('Ошибка загрузки стратегий:', err)
      setError('Не удалось загрузить стратегии')
    } finally {
      setLoading(false)
    }
  }

  const getStrategyIcon = (strategyId: string): string => {
    const icons: Record<string, string> = {
      conservative_income: '🛡️',
      balanced_multi_asset: '⚖️',
      algorithmic_diversified: '🤖',
      crypto_balanced: '₿',
      crypto_aggressive: '🚀',
      venture_growth: '🌱',
      dividend_yield: '💵',
      capital_protection: '🏦',
    }
    return icons[strategyId] || '📊'
  }

  const getRiskBadge = (riskLevel?: number): { label: string; color: string } => {
    if (riskLevel === 1) return { label: 'Низкий риск', color: 'bg-green-100 text-green-800' }
    if (riskLevel === 2) return { label: 'Низко-средний', color: 'bg-blue-100 text-blue-800' }
    if (riskLevel === 3) return { label: 'Средний риск', color: 'bg-yellow-100 text-yellow-800' }
    if (riskLevel === 4) return { label: 'Средне-высокий', color: 'bg-orange-100 text-orange-800' }
    if (riskLevel === 5) return { label: 'Высокий риск', color: 'bg-red-100 text-red-800' }
    return { label: 'Неизвестный', color: 'bg-slate-100 text-slate-800' }
  }

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="text-center">
          <div className="animate-spin w-12 h-12 border-4 border-primary border-t-transparent rounded-full mx-auto mb-4"></div>
          <p className="text-slate-600">Подбираем стратегии...</p>
        </div>
      </div>
    )
  }

  const topStrategies = strategies.slice(0, 3)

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
          <h1 className="text-3xl font-bold text-slate-900 mb-2">Инвестиционные стратегии</h1>
          <p className="text-slate-600">
            для цели: <span className="font-semibold">{selectedGoal?.name}</span>
          </p>
        </div>

        {error && (
          <div className="mb-6 p-4 bg-red-50 border border-red-200 rounded-lg">
            <p className="text-red-700 text-sm">{error}</p>
          </div>
        )}

        {/* Goal info card */}
        <div className="bg-white rounded-2xl shadow-lg p-6 mb-8 border-l-4 border-primary">
          <h3 className="font-semibold text-slate-900 mb-2">Ваша цель:</h3>
          <div className="space-y-2">
            <p className="text-slate-700">{selectedGoal?.description}</p>
            {selectedGoal?.user_wording && (
              <p className="text-sm text-slate-500 italic">
                "{selectedGoal.user_wording}"
              </p>
            )}
          </div>
        </div>

        {/* Strategies */}
        <div className="space-y-4 mb-8">
          {topStrategies.map((strategy, idx) => {
            const riskBadge = getRiskBadge(strategy.risk_level)
            const isTopChoice = idx === 0

            return (
              <div
                key={strategy.strategy_id}
                className={`rounded-2xl overflow-hidden shadow-lg hover:shadow-xl transition-all ${
                  isTopChoice ? 'ring-2 ring-primary shadow-2xl' : 'bg-white'
                }`}
              >
                <div className={`${isTopChoice ? 'bg-gradient-to-r from-primary to-secondary' : 'bg-white'}`}>
                  <div className={`p-6 ${isTopChoice ? 'text-white' : ''}`}>
                    <div className="flex items-start justify-between mb-4">
                      <div className="flex items-start space-x-4">
                        <span className="text-4xl">{getStrategyIcon(strategy.strategy_id)}</span>
                        <div>
                          <div className="flex items-center space-x-2 mb-2">
                            <h3 className={`text-lg font-bold ${isTopChoice ? 'text-white' : 'text-slate-900'}`}>
                              {strategy.name}
                            </h3>
                            {isTopChoice && (
                              <span className="bg-yellow-300 text-slate-900 text-xs font-bold px-2 py-1 rounded-full">
                                ⭐ РЕКОМЕНДУЕТСЯ
                              </span>
                            )}
                          </div>
                          <span className={`inline-block text-xs font-semibold px-3 py-1 rounded-full ${riskBadge.color}`}>
                            {riskBadge.label}
                          </span>
                        </div>
                      </div>
                      {strategy.score && (
                        <div className={`text-right ${isTopChoice ? 'text-white' : ''}`}>
                          <p className="text-2xl font-bold">{Math.round(strategy.score)}/100</p>
                          <p className={`text-xs ${isTopChoice ? 'text-white/80' : 'text-slate-500'}`}>
                            оценка
                          </p>
                        </div>
                      )}
                    </div>

                    {strategy.description && (
                      <p className={`text-sm ${isTopChoice ? 'text-white/90' : 'text-slate-600'} mb-4`}>
                        {strategy.description}
                      </p>
                    )}

                    <button
                      onClick={onComplete}
                      className={`w-full font-bold py-3 px-4 rounded-lg transition-all active:scale-95 ${
                        isTopChoice
                          ? 'bg-white text-primary hover:bg-slate-100'
                          : 'bg-gradient-to-r from-primary to-secondary text-white hover:shadow-lg'
                      }`}
                    >
                      {isTopChoice ? 'Выбрать рекомендуемую ✓' : 'Выбрать'}
                    </button>
                  </div>
                </div>
              </div>
            )
          })}
        </div>

        {/* Info card */}
        <div className="bg-white rounded-2xl shadow-lg p-6 mb-8">
          <h3 className="font-semibold text-slate-900 mb-3">Как мы подбирали стратегии?</h3>
          <div className="space-y-2 text-sm text-slate-600">
            <p>✓ Проверили вашего риск-аппетита</p>
            <p>✓ Оценили временный горизонт цели</p>
            <p>✓ Выбрали стратегии по вашему бюджету</p>
            <p>✓ Ранжировали по совместимости</p>
          </div>
        </div>

        {/* Complete button */}
        <button
          onClick={onComplete}
          className="w-full bg-gradient-to-r from-green-500 to-emerald-500 text-white font-bold py-4 px-6 rounded-lg hover:shadow-lg transition-all active:scale-95"
        >
          Завершить и вернуться в начало
        </button>
      </div>
    </div>
  )
}
