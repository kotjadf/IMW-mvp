import React, { useEffect, useMemo, useState } from 'react'
import { profileApi, IndustryGroup, ProfilePreferences } from '../services/api'

interface PreferenceSetupProps {
  userId: string
  onContinue: (preferences: ProfilePreferences) => void
  onBack: () => void
}

const DEFAULT_PREFERENCES: ProfilePreferences = {
  industries: {
    selected_groups: [],
    selected_items: [],
  },
  constraints: {
    esg_importance: 'medium',
    income_preference: 'balanced',
    tax_residency: 'unspecified',
    liquidity_days: 30,
    allow_leverage_derivatives: false,
    max_drawdown_pct: 20,
  },
}

export default function PreferenceSetup({ userId, onContinue, onBack }: PreferenceSetupProps) {
  const [industryGroups, setIndustryGroups] = useState<Record<string, IndustryGroup>>({})
  const [preferences, setPreferences] = useState<ProfilePreferences>(DEFAULT_PREFERENCES)
  const [loading, setLoading] = useState(true)
  const [saving, setSaving] = useState(false)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    void bootstrap()
  }, [userId])

  const selectedItems = useMemo(() => new Set(preferences.industries.selected_items), [preferences])

  const bootstrap = async () => {
    try {
      setLoading(true)
      const [catalog, savedPreferences] = await Promise.all([
        profileApi.getPreferenceCatalog(),
        profileApi.getPreferences(userId),
      ])
      setIndustryGroups(catalog)
      setPreferences(savedPreferences || DEFAULT_PREFERENCES)
    } catch (err: any) {
      console.error('Ошибка загрузки preference-настроек:', err)
      setError('Не удалось загрузить настройки. Попробуйте еще раз.')
    } finally {
      setLoading(false)
    }
  }

  const toggleGroup = (groupId: string) => {
    const groupItems = Object.keys(industryGroups[groupId]?.items || {})

    setPreferences((prev) => {
      const selected = new Set(prev.industries.selected_groups)
      const selectedItemsSet = new Set(prev.industries.selected_items)

      if (selected.has(groupId)) {
        selected.delete(groupId)
        groupItems.forEach((itemId) => selectedItemsSet.delete(itemId))
      } else {
        selected.add(groupId)
        groupItems.forEach((itemId) => selectedItemsSet.add(itemId))
      }

      return {
        ...prev,
        industries: {
          selected_groups: Array.from(selected),
          selected_items: Array.from(selectedItemsSet),
        },
      }
    })
  }

  const toggleItem = (itemId: string, groupId: string) => {
    setPreferences((prev) => {
      const selected = new Set(prev.industries.selected_items)
      const selectedGroups = new Set(prev.industries.selected_groups)

      if (selected.has(itemId)) {
        selected.delete(itemId)
      } else {
        selected.add(itemId)
        selectedGroups.add(groupId)
      }

      return {
        ...prev,
        industries: {
          selected_groups: Array.from(selectedGroups),
          selected_items: Array.from(selected),
        },
      }
    })
  }

  const saveAndContinue = async () => {
    try {
      setSaving(true)
      setError(null)
      const saved = await profileApi.updatePreferences(userId, preferences)
      onContinue(saved)
    } catch (err: any) {
      console.error('Ошибка сохранения preference-настроек:', err)
      setError(err.response?.data?.detail || 'Не удалось сохранить настройки')
    } finally {
      setSaving(false)
    }
  }

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="text-center">
          <div className="animate-spin w-12 h-12 border-4 border-primary border-t-transparent rounded-full mx-auto mb-4"></div>
          <p className="text-slate-600">Загружаем настройки инвестора...</p>
        </div>
      </div>
    )
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-50 to-slate-100 py-8 px-4">
      <div className="max-w-3xl mx-auto">
        <div className="mb-8">
          <button
            onClick={onBack}
            className="flex items-center space-x-2 text-primary font-semibold mb-4 hover:text-secondary transition-colors"
          >
            <span>←</span>
            <span>Назад</span>
          </button>
          <h1 className="text-3xl font-bold text-slate-900 mb-2">Этические и продуктовые ограничения</h1>
          <p className="text-slate-600">
            Отметьте индустрии, в которые вы не хотите инвестировать. Система исключит их из рекомендаций.
          </p>
        </div>

        {error && (
          <div className="mb-6 p-4 bg-red-50 border border-red-200 rounded-lg">
            <p className="text-red-700 text-sm">{error}</p>
          </div>
        )}

        <div className="bg-white rounded-2xl shadow-lg p-6 mb-8">
          <h2 className="text-sm font-semibold text-slate-900 mb-4 uppercase tracking-wide">Группы индустрий</h2>
          <div className="space-y-4">
            {Object.entries(industryGroups).map(([groupId, groupData]) => {
              const isGroupSelected = preferences.industries.selected_groups.includes(groupId)

              return (
                <div key={groupId} className="p-4 rounded-xl border border-slate-200">
                  <button
                    onClick={() => toggleGroup(groupId)}
                    className="w-full flex items-center justify-between text-left"
                    type="button"
                  >
                    <span className="font-semibold text-slate-900">{groupData.label}</span>
                    <span
                      className={`text-xs font-bold px-2 py-1 rounded ${
                        isGroupSelected ? 'bg-primary text-white' : 'bg-slate-200 text-slate-700'
                      }`}
                    >
                      {isGroupSelected ? 'Выбрана' : 'Не выбрана'}
                    </span>
                  </button>

                  <div className="grid sm:grid-cols-2 gap-2 mt-4">
                    {Object.entries(groupData.items).map(([itemId, itemLabel]) => {
                      const isSelected = selectedItems.has(itemId)

                      return (
                        <button
                          key={itemId}
                          onClick={() => toggleItem(itemId, groupId)}
                          className={`text-left px-3 py-2 rounded-lg border text-sm transition-colors ${
                            isSelected
                              ? 'border-primary bg-primary/10 text-primary'
                              : 'border-slate-200 bg-white text-slate-700 hover:border-primary/30'
                          }`}
                          type="button"
                        >
                          {itemLabel}
                        </button>
                      )
                    })}
                  </div>
                </div>
              )
            })}
          </div>
        </div>

        <div className="bg-white rounded-2xl shadow-lg p-6 mb-8">
          <h2 className="text-sm font-semibold text-slate-900 mb-4 uppercase tracking-wide">Дополнительные параметры</h2>

          <div className="grid gap-4 sm:grid-cols-2">
            <label className="block">
              <span className="text-sm text-slate-700">ESG-важность</span>
              <select
                value={preferences.constraints.esg_importance}
                onChange={(e) =>
                  setPreferences((prev) => ({
                    ...prev,
                    constraints: { ...prev.constraints, esg_importance: e.target.value },
                  }))
                }
                className="w-full mt-1 p-2 border border-slate-300 rounded-lg"
              >
                <option value="low">Низкая</option>
                <option value="medium">Средняя</option>
                <option value="high">Высокая</option>
              </select>
            </label>

            <label className="block">
              <span className="text-sm text-slate-700">Дивиденды vs рост</span>
              <select
                value={preferences.constraints.income_preference}
                onChange={(e) =>
                  setPreferences((prev) => ({
                    ...prev,
                    constraints: { ...prev.constraints, income_preference: e.target.value },
                  }))
                }
                className="w-full mt-1 p-2 border border-slate-300 rounded-lg"
              >
                <option value="growth">Рост капитала</option>
                <option value="balanced">Баланс</option>
                <option value="income">Дивидендный доход</option>
              </select>
            </label>

            <label className="block">
              <span className="text-sm text-slate-700">Налоговое резидентство</span>
              <input
                type="text"
                value={preferences.constraints.tax_residency}
                onChange={(e) =>
                  setPreferences((prev) => ({
                    ...prev,
                    constraints: { ...prev.constraints, tax_residency: e.target.value },
                  }))
                }
                className="w-full mt-1 p-2 border border-slate-300 rounded-lg"
                placeholder="KZ, RU, US..."
              />
            </label>

            <label className="block">
              <span className="text-sm text-slate-700">Нужная ликвидность (дней)</span>
              <input
                type="number"
                min={1}
                max={365}
                value={preferences.constraints.liquidity_days}
                onChange={(e) =>
                  setPreferences((prev) => ({
                    ...prev,
                    constraints: { ...prev.constraints, liquidity_days: Number(e.target.value) || 30 },
                  }))
                }
                className="w-full mt-1 p-2 border border-slate-300 rounded-lg"
              />
            </label>

            <label className="block">
              <span className="text-sm text-slate-700">Макс. просадка (%)</span>
              <input
                type="number"
                min={5}
                max={80}
                value={preferences.constraints.max_drawdown_pct}
                onChange={(e) =>
                  setPreferences((prev) => ({
                    ...prev,
                    constraints: { ...prev.constraints, max_drawdown_pct: Number(e.target.value) || 20 },
                  }))
                }
                className="w-full mt-1 p-2 border border-slate-300 rounded-lg"
              />
            </label>

            <label className="flex items-center gap-3 mt-6">
              <input
                type="checkbox"
                checked={preferences.constraints.allow_leverage_derivatives}
                onChange={(e) =>
                  setPreferences((prev) => ({
                    ...prev,
                    constraints: { ...prev.constraints, allow_leverage_derivatives: e.target.checked },
                  }))
                }
              />
              <span className="text-sm text-slate-700">Разрешить плечо/деривативы</span>
            </label>
          </div>
        </div>

        <button
          onClick={saveAndContinue}
          disabled={saving}
          className="w-full bg-gradient-to-r from-primary to-secondary text-white font-bold py-4 px-6 rounded-lg hover:shadow-lg transition-all active:scale-95 disabled:opacity-50"
        >
          {saving ? 'Сохраняем...' : 'Сохранить и продолжить'}
        </button>
      </div>
    </div>
  )
}
