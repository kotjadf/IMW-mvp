import React from 'react'

interface ProfileVectorData {
  financial_readiness: string
  risk_appetite: string
  time_horizon: string
  income_stability: string
  family_responsibility: string
  entrepreneurial_spirit: string
  localization: string
}

interface ProfileSummaryProps {
  profile: {
    profile_vector: ProfileVectorData
    profile_label: string
    contribution_cluster: string
    conflicts: string[]
    confidence: number
  }
  onContinue: () => void
  onRedo: () => void
}

export default function ProfileSummary({
  profile,
  onContinue,
  onRedo,
}: ProfileSummaryProps) {
  const getProfileEmoji = (label: string): string => {
    const emojiMap: Record<string, string> = {
      'Steady Builder': '🏗️',
      'Ambitious Grower': '📈',
      'Protective Planner': '🛡️',
      'Experienced Guide': '🎓',
      'Active Creator': '✨',
      'Early Explorer': '🚀',
    }
    return emojiMap[label] || '👤'
  }

  const getProfileDescription = (label: string): string => {
    const descriptions: Record<string, string> = {
      'Steady Builder': 'Вы предпочитаете стабильный рост с умеренным риском',
      'Ambitious Grower': 'Вы стремитесь к значительному росту капитала',
      'Protective Planner': 'Вы цените безопасность и предсказуемость',
      'Experienced Guide': 'У вас большой опыт в инвестициях',
      'Active Creator': 'Вы активно создаёте и растите бизнес',
      'Early Explorer': 'Вы только начинаете инвестировать',
    }
    return descriptions[label] || 'Ваш финансовый профиль'
  }

  const dimensionLabels: Record<string, string> = {
    financial_readiness: 'Финансовая готовность',
    risk_appetite: 'Аппетит к риску',
    time_horizon: 'Временный горизонт',
    income_stability: 'Стабильность дохода',
    family_responsibility: 'Семейная ответственность',
    entrepreneurial_spirit: 'Предпринимательский дух',
    localization: 'Локация',
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-50 to-slate-100 py-8 px-4">
      <div className="max-w-2xl mx-auto">
        {/* Profile Card */}
        <div className="bg-white rounded-2xl shadow-xl overflow-hidden mb-8">
          {/* Profile header */}
          <div className="bg-gradient-to-r from-primary to-secondary p-8 text-white text-center">
            <div className="text-6xl mb-4">{getProfileEmoji(profile.profile_label)}</div>
            <h1 className="text-3xl font-bold mb-2">{profile.profile_label}</h1>
            <p className="text-white/90">{getProfileDescription(profile.profile_label)}</p>
          </div>

          {/* Profile stats */}
          <div className="p-8">
            {/* Confidence */}
            <div className="mb-8">
              <div className="flex items-center justify-between mb-2">
                <span className="text-sm font-medium text-slate-600">Уверенность в профиле</span>
                <span className="text-sm font-bold text-primary">
                  {Math.round(profile.confidence * 100)}%
                </span>
              </div>
              <div className="w-full h-2 bg-slate-200 rounded-full overflow-hidden">
                <div
                  className="h-full bg-gradient-to-r from-primary to-secondary transition-all"
                  style={{ width: `${profile.confidence * 100}%` }}
                ></div>
              </div>
            </div>

            {/* Cluster info */}
            <div className="mb-8 p-4 bg-slate-50 rounded-lg">
              <p className="text-sm text-slate-600 mb-1">Уровень инвестиций</p>
              <p className="text-lg font-bold text-slate-900">
                {profile.contribution_cluster === 'low'
                  ? '💰 Начинающий (2-5% дохода)'
                  : profile.contribution_cluster === 'medium'
                  ? '💵 Опытный (8-12% дохода)'
                  : '💸 Активный (>10% дохода)'}
              </p>
            </div>

            {/* Profile dimensions */}
            <div className="mb-8">
              <h3 className="text-sm font-semibold text-slate-900 mb-4 uppercase tracking-wide">
                Ваши характеристики
              </h3>
              <div className="grid grid-cols-2 gap-4">
                {Object.entries(profile.profile_vector).map(([key, value]) => (
                  <div
                    key={key}
                    className="p-4 bg-gradient-to-br from-primary/5 to-secondary/5 rounded-lg border border-primary/10"
                  >
                    <p className="text-xs text-slate-600 mb-1">
                      {dimensionLabels[key] || key}
                    </p>
                    <p className="text-sm font-bold text-slate-900">{value}</p>
                  </div>
                ))}
              </div>
            </div>

            {/* Conflicts warning */}
            {profile.conflicts.length > 0 && (
              <div className="p-4 bg-yellow-50 border border-yellow-200 rounded-lg mb-8">
                <p className="text-sm font-semibold text-yellow-900 mb-2">⚠️ Заметили противоречия:</p>
                <ul className="text-sm text-yellow-800 space-y-1">
                  {profile.conflicts.map((conflict, idx) => (
                    <li key={idx}>• {conflict}</li>
                  ))}
                </ul>
              </div>
            )}
          </div>
        </div>

        {/* Info card */}
        <div className="bg-white rounded-2xl shadow-lg p-6 mb-8">
          <h3 className="font-semibold text-slate-900 mb-3">Как мы это определили?</h3>
          <p className="text-slate-600 text-sm leading-relaxed">
            Основываясь на карточках, которые вы выбрали, мы создали ваш финансовый профиль. Это поможет нам
            предложить цели и стратегии, которые действительно подходят вам.
          </p>
        </div>

        {/* Action buttons */}
        <div className="space-y-3 mb-8">
          <button
            onClick={onContinue}
            className="w-full bg-gradient-to-r from-primary to-secondary text-white font-bold py-4 px-6 rounded-lg hover:shadow-lg transition-all active:scale-95"
          >
            Продолжить к целям →
          </button>
          <button
            onClick={onRedo}
            className="w-full bg-slate-200 text-slate-900 font-bold py-4 px-6 rounded-lg hover:bg-slate-300 transition-all active:scale-95"
          >
            Переделать профиль
          </button>
        </div>
      </div>
    </div>
  )
}
