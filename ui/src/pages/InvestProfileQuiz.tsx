import React, { useEffect, useMemo, useState } from 'react'
import { investProfileApi, InvestQuestion, InvestProfileResult } from '../services/api'
import SwipeCard from '../components/SwipeCard'

interface InvestProfileQuizProps {
  onComplete: () => void
  onBack: () => void
}

export default function InvestProfileQuiz({ onComplete, onBack }: InvestProfileQuizProps) {
  const [questions, setQuestions] = useState<InvestQuestion[]>([])
  const [answers, setAnswers] = useState<Record<string, boolean>>({})
  const [currentIndex, setCurrentIndex] = useState(0)
  const [loading, setLoading] = useState(true)
  const [submitting, setSubmitting] = useState(false)
  const [result, setResult] = useState<InvestProfileResult | null>(null)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    investProfileApi.getQuestions()
      .then(qs => {
        setQuestions(qs)
        setAnswers({})
        setCurrentIndex(0)
      })
      .catch(() => setError('Не удалось загрузить вопросы'))
      .finally(() => setLoading(false))
  }, [])

  const handleSubmit = async (payloadAnswers: Record<string, boolean>) => {
    setSubmitting(true)
    setError(null)
    try {
      const data = await investProfileApi.getProposal(payloadAnswers, 5)
      setResult(data)
    } catch {
      setError('Ошибка при расчёте профиля')
    } finally {
      setSubmitting(false)
    }
  }

  const handleSwipe = (direction: 'left' | 'right') => {
    if (submitting || currentIndex >= questions.length) {
      return
    }

    const currentQuestion = questions[currentIndex]
    const nextAnswers = {
      ...answers,
      [currentQuestion.id]: direction === 'right',
    }

    setAnswers(nextAnswers)

    const isLastQuestion = currentIndex === questions.length - 1
    if (isLastQuestion) {
      void handleSubmit(nextAnswers)
      return
    }

    setCurrentIndex((prev) => prev + 1)
  }

  const handleBack = () => {
    if (currentIndex === 0) {
      onBack()
      return
    }

    const prevQuestion = questions[currentIndex - 1]
    setAnswers((prev) => {
      const copy = { ...prev }
      delete copy[prevQuestion.id]
      return copy
    })
    setCurrentIndex((prev) => prev - 1)
  }

  const questionCards = useMemo(
    () => questions.map((q, idx) => ({
      id: q.id,
      label: `Вопрос ${idx + 1} из ${questions.length}`,
      description: q.text,
    })),
    [questions],
  )

  const total = questions.length
  const progress = total ? ((currentIndex + 1) / total) * 100 : 0
  const currentCard = questionCards[currentIndex]

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="text-slate-500">Загрузка вопросов…</div>
      </div>
    )
  }

  if (result) {
    return <PortfolioResult result={result} onFinish={onComplete} />
  }

  if (questions.length === 0) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-slate-50 to-slate-100 p-4">
        <div className="max-w-lg mx-auto pt-12">
          <div className="bg-white rounded-2xl p-6 shadow-sm text-center">
            <h1 className="text-xl font-bold text-slate-900 mb-2">Инвестиционный профиль</h1>
            <p className="text-slate-600 text-sm mb-4">
              {error || 'Не удалось загрузить вопросы. Попробуйте позже.'}
            </p>
            <button
              onClick={onBack}
              className="w-full py-3 bg-primary text-white rounded-xl font-semibold"
            >
              Назад
            </button>
          </div>
        </div>
      </div>
    )
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-50 to-slate-100 p-4">
      <div className="max-w-lg mx-auto">
        {/* Header */}
        <div className="flex items-center mb-6 pt-4">
          <button onClick={handleBack} className="text-primary text-sm flex items-center gap-1 hover:underline">
            ← Назад
          </button>
        </div>

        <h1 className="text-2xl font-bold text-slate-900 mb-1">Инвестиционный профиль</h1>
        <p className="text-slate-500 text-sm mb-6">
          Ответьте на {total} вопросов — получите персональный портфель
        </p>

        {/* Progress bar */}
        <div className="w-full bg-slate-200 rounded-full h-1.5 mb-6">
          <div
            className="bg-primary h-1.5 rounded-full transition-all"
            style={{ width: `${progress}%` }}
          />
        </div>

        {error && (
          <div className="bg-red-50 border border-red-200 rounded-xl p-3 text-red-700 text-sm mb-4">
            {error}
          </div>
        )}

        {/* Current swipe card */}
        <div className="relative h-[480px] mb-6">
          {currentCard && (
            <SwipeCard
              card={currentCard}
              onSwipe={handleSwipe}
              isActive={true}
            />
          )}
        </div>

        <div className="grid grid-cols-2 gap-3">
          <button
            onClick={() => handleSwipe('left')}
            disabled={submitting}
            className="py-3 rounded-xl bg-red-50 text-red-600 font-semibold border border-red-200 disabled:opacity-50"
          >
            ← Нет
          </button>
          <button
            onClick={() => handleSwipe('right')}
            disabled={submitting}
            className="py-3 rounded-xl bg-green-50 text-green-600 font-semibold border border-green-200 disabled:opacity-50"
          >
            Да →
          </button>
        </div>
        <p className="text-center text-xs text-slate-400 mt-2">
          Свайп влево = Нет, свайп вправо = Да
        </p>
        {submitting && (
          <p className="text-center text-sm text-slate-600 mt-3">Рассчитываем профиль и портфель…</p>
        )}
      </div>
    </div>
  )
}

function PortfolioResult({ result, onFinish }: { result: InvestProfileResult; onFinish: () => void }) {
  const { profile, portfolio } = result
  const productSuggestions = result?.products || []
  const riskRecommendations = portfolio?.risk_profile_recommendations || []
  const positions = portfolio?.positions || []
  const totalAllocation = portfolio?.total_allocation_pct ?? 0
  const portfolioRationale = portfolio?.portfolio_rationale || 'Подборка портфеля сформирована по текущему риск-профилю.'
  const typeColors: Record<string, string> = {
    'Агрессивный': 'text-red-600 bg-red-50 border-red-200',
    'Умеренный': 'text-yellow-700 bg-yellow-50 border-yellow-200',
    'Консервативный': 'text-green-700 bg-green-50 border-green-200',
  }
  const typeColor = typeColors[profile.investor_type] || 'text-slate-700 bg-slate-100 border-slate-200'

  const axisLabels: Record<string, string> = {
    risk: 'Риск',
    exp: 'Опыт',
    goal: 'Цель',
    liq: 'Ликвидность',
    size: 'Капитал',
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-50 to-slate-100 p-4">
      <div className="max-w-lg mx-auto pt-4">

        {/* Investor type badge */}
        <div className="text-center mb-6">
          <div className={`inline-block border-2 rounded-2xl px-5 py-2 font-bold text-lg ${typeColor}`}>
            {profile.investor_type} инвестор
          </div>
          <p className="text-slate-500 text-sm mt-2">Суммарный балл: {Math.round(profile.total_score)} / 100</p>
        </div>

        {/* Axes */}
        <div className="bg-white rounded-2xl p-5 shadow-sm mb-4">
          <h3 className="font-semibold text-slate-800 mb-3 text-sm">Профиль по осям</h3>
          <div className="space-y-2">
            {Object.entries(profile.axis_pct).map(([axis, pct]) => (
              <div key={axis} className="flex items-center gap-3">
                <span className="text-xs text-slate-500 w-20">{axisLabels[axis] || axis}</span>
                <div className="flex-1 bg-slate-100 rounded-full h-2">
                  <div
                    className="bg-primary h-2 rounded-full transition-all"
                    style={{ width: `${Math.round(pct)}%` }}
                  />
                </div>
                <span className="text-xs font-medium text-slate-700 w-8 text-right">{Math.round(pct)}%</span>
              </div>
            ))}
          </div>
        </div>

        {/* Portfolio positions */}
        <div className="bg-white rounded-2xl p-5 shadow-sm mb-4">
          <h3 className="font-semibold text-slate-800 mb-1 text-sm">Подборка продуктов из БД</h3>
          <p className="text-xs text-slate-400 mb-3">Берем реальные продукты из таблицы products и ранжируем по fit_score.</p>
          <div className="space-y-2 mb-4">
            {productSuggestions.map((item, idx) => (
              <div key={item.product_id} className="flex items-center justify-between rounded-lg bg-slate-50 px-3 py-2">
                <div className="min-w-0 pr-3">
                  <p className="text-sm text-slate-800 truncate">{idx + 1}. {item.name}</p>
                  {item.reasons?.length > 0 && (
                    <p className="text-xs text-slate-500 truncate">{item.reasons[0]}</p>
                  )}
                </div>
                <span className="text-xs font-semibold text-primary shrink-0">{Math.round(item.fit_score)}%</span>
              </div>
            ))}
          </div>

          <h3 className="font-semibold text-slate-800 mb-1 text-sm">Предлагаемый портфель</h3>
          <p className="text-xs text-slate-400 mb-3">{portfolioRationale}</p>

          {riskRecommendations.length > 0 && (
            <div className="mb-4 rounded-xl border border-primary/20 bg-primary/5 p-3">
              <p className="text-xs font-semibold text-primary mb-2 uppercase tracking-wide">
                Рекомендации по риск-профилю
              </p>
              <ul className="space-y-1">
                {riskRecommendations.map((tip, idx) => (
                  <li key={idx} className="text-xs text-slate-700">• {tip}</li>
                ))}
              </ul>
            </div>
          )}

          <div className="space-y-3">
            {positions.map((pos, i) => (
              <div key={pos.product_id} className="flex items-start gap-3">
                <div className="w-8 h-8 rounded-xl bg-primary/10 flex items-center justify-center shrink-0">
                  <span className="text-xs font-bold text-primary">{i + 1}</span>
                </div>
                <div className="flex-1 min-w-0">
                  <div className="flex items-center justify-between gap-2">
                    <span className="text-sm font-medium text-slate-800 truncate">{pos.name}</span>
                    <span className="text-sm font-bold text-primary shrink-0">{pos.allocation_pct}%</span>
                  </div>
                  {/* Allocation bar */}
                  <div className="w-full bg-slate-100 rounded-full h-1.5 mt-1">
                    <div
                      className="bg-primary/60 h-1.5 rounded-full"
                      style={{ width: `${pos.allocation_pct}%` }}
                    />
                  </div>
                  {pos.reasons.length > 0 && (
                    <p className="text-xs text-slate-400 mt-1 truncate">{pos.reasons[0]}</p>
                  )}
                </div>
              </div>
            ))}
          </div>
          <div className="mt-3 pt-3 border-t border-slate-100 flex justify-between">
            <span className="text-xs text-slate-500">Итого</span>
            <span className="text-xs font-bold text-slate-800">{totalAllocation}%</span>
          </div>
        </div>

        {/* Key facts */}
        <div className="grid grid-cols-2 gap-3 mb-6">
          <div className="bg-white rounded-xl p-3 shadow-sm text-center">
            <p className="text-xs text-slate-400">Горизонт</p>
            <p className="font-bold text-slate-800">{profile.horizon_months_target} мес</p>
          </div>
          <div className="bg-white rounded-xl p-3 shadow-sm text-center">
            <p className="text-xs text-slate-400">Капитал</p>
            <p className="font-bold text-slate-800">{profile.capital_available_now > 0 ? 'Есть' : 'Нет'}</p>
          </div>
          <div className="bg-white rounded-xl p-3 shadow-sm text-center">
            <p className="text-xs text-slate-400">Ликвидность</p>
            <p className="font-bold text-slate-800">{profile.requires_high_liquidity ? 'Важна' : 'Не критична'}</p>
          </div>
          <div className="bg-white rounded-xl p-3 shadow-sm text-center">
            <p className="text-xs text-slate-400">Валюта</p>
            <p className="font-bold text-slate-800">{profile.prefers_global_currency ? 'Мировая' : 'Местная'}</p>
          </div>
        </div>

        <button
          onClick={onFinish}
          className="w-full py-4 bg-primary text-white rounded-2xl font-semibold text-base"
        >
          Завершить
        </button>
      </div>
    </div>
  )
}
