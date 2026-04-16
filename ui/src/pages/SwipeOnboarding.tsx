import React, { useEffect, useState } from 'react'
import SwipeCard from '../components/SwipeCard'
import { swipeApi, SwipeCard as ISwipeCard } from '../services/api'

interface SwipeOnboardingProps {
  userId: string
  onProfileComplete: (profile: any) => void
}

export default function SwipeOnboarding({ userId, onProfileComplete }: SwipeOnboardingProps) {
  const [cards, setCards] = useState<ISwipeCard[]>([])
  const [currentIndex, setCurrentIndex] = useState(0)
  const [selectedCards, setSelectedCards] = useState<string[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [submitting, setSubmitting] = useState(false)
  const [cardStack, setCardStack] = useState<ISwipeCard[]>([])

  useEffect(() => {
    loadCards()
  }, [])

  useEffect(() => {
    if (cards.length > 0) {
      setCardStack(cards)
    }
  }, [cards])

  const loadCards = async () => {
    try {
      setLoading(true)
      setError(null)
      const cardsData = await swipeApi.getCards()
      if (!cardsData || cardsData.length === 0) {
        setCards([])
        setCardStack([])
        setError('Карточки пока недоступны. Проверьте, что backend запущен, и попробуйте снова.')
        return
      }
      setCards(cardsData)
    } catch (err) {
      console.error('Ошибка загрузки карточек:', err)
      setError('Не удалось загрузить карточки. Попробуйте позже.')
    } finally {
      setLoading(false)
    }
  }

  const handleSwipe = (direction: 'left' | 'right') => {
    if (currentIndex >= cardStack.length) return

    const currentCard = cardStack[currentIndex]
    
    if (direction === 'right') {
      setSelectedCards([...selectedCards, currentCard.id])
    }

    setCurrentIndex(currentIndex + 1)
  }

  const handleSubmit = async () => {
    if (selectedCards.length < 2) {
      setError('Выберите минимум 2 карточки')
      return
    }

    try {
      setSubmitting(true)
      const profile = await swipeApi.submitSwipes(userId, selectedCards)
      onProfileComplete(profile)
    } catch (err: any) {
      console.error('Ошибка отправки:', err)
      setError(err.response?.data?.detail || 'Ошибка при обработке профиля')
    } finally {
      setSubmitting(false)
    }
  }

  const handleSkip = () => {
    setCurrentIndex(currentIndex + 1)
  }

  const handleUndo = () => {
    if (currentIndex > 0) {
      setCurrentIndex(currentIndex - 1)
      setSelectedCards(selectedCards.slice(0, -1))
    }
  }

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="text-center">
          <div className="animate-spin w-12 h-12 border-4 border-primary border-t-transparent rounded-full mx-auto mb-4"></div>
          <p className="text-slate-600">Загружаем карточки...</p>
        </div>
      </div>
    )
  }

  if (cardStack.length === 0) {
    return (
      <div className="min-h-screen flex flex-col items-center justify-center p-4">
        <div className="max-w-md w-full text-center">
          <div className="text-6xl mb-4">⚠️</div>
          <h1 className="text-2xl font-bold text-slate-900 mb-2">Карточки не загружены</h1>
          <p className="text-slate-600 mb-6">
            {error || 'Не удалось получить карточки для профилирования.'}
          </p>
          <button
            onClick={loadCards}
            className="w-full bg-gradient-to-r from-primary to-secondary text-white font-bold py-3 px-6 rounded-lg hover:shadow-lg transition-all active:scale-95"
          >
            Повторить загрузку
          </button>
        </div>
      </div>
    )
  }

  if (currentIndex >= cardStack.length) {
    return (
      <div className="min-h-screen flex flex-col items-center justify-center p-4">
        <div className="max-w-md w-full text-center">
          <div className="mb-6">
            <div className="text-6xl mb-4">✨</div>
            <h1 className="text-3xl font-bold text-slate-900 mb-2">Готово!</h1>
            <p className="text-slate-600 mb-2">
              Вы выбрали {selectedCards.length} карточек из {cardStack.length}
            </p>
          </div>

          {error && (
            <div className="mb-6 p-4 bg-red-50 border border-red-200 rounded-lg">
              <p className="text-red-700 text-sm">{error}</p>
            </div>
          )}

          <div className="space-y-3">
            <button
              onClick={handleSubmit}
              disabled={submitting || selectedCards.length < 2}
              className={`w-full font-bold py-3 px-6 rounded-lg transition-all duration-200 ${
                submitting || selectedCards.length < 2
                  ? 'bg-slate-300 text-slate-500 cursor-not-allowed'
                  : 'bg-gradient-to-r from-primary to-secondary text-white hover:shadow-lg active:scale-95'
              }`}
            >
              {submitting ? 'Обработка...' : 'Создать профиль'}
            </button>

            <button
              onClick={() => {
                setCurrentIndex(0)
                setSelectedCards([])
              }}
              className="w-full text-primary font-semibold py-3 px-6 rounded-lg hover:bg-primary/10 transition-all"
            >
              Начать заново
            </button>
          </div>
        </div>
      </div>
    )
  }

  const currentCard = cardStack[currentIndex]
  const progress = ((currentIndex + 1) / cardStack.length) * 100

  return (
    <div className="min-h-screen flex flex-col bg-gradient-to-br from-slate-50 to-slate-100">
      {/* Header */}
      <div className="p-4 md:p-6">
        <div className="max-w-4xl mx-auto">
          <div className="flex items-center justify-between mb-4">
            <h1 className="text-2xl font-bold text-slate-900">Кто вы?</h1>
            <span className="text-sm text-slate-600">
              {currentIndex + 1} / {cardStack.length}
            </span>
          </div>
          <div className="w-full h-2 bg-slate-200 rounded-full overflow-hidden">
            <div
              className="h-full bg-gradient-to-r from-primary to-secondary transition-all duration-300"
              style={{ width: `${progress}%` }}
            ></div>
          </div>
        </div>
      </div>

      {/* Main card area */}
      <div className="flex-1 flex flex-col items-center justify-center px-4 py-8 relative">
        <div className="w-full max-w-4xl h-96 md:h-full md:max-h-96 relative">
          {cardStack.slice(currentIndex, currentIndex + 2).map((card, idx) => (
            <SwipeCard
              key={card.id}
              card={card}
              onSwipe={handleSwipe}
              isActive={idx === 0}
            />
          ))}
        </div>
      </div>

      {/* Bottom controls */}
      <div className="p-4 md:p-6 bg-white border-t border-slate-200">
        <div className="max-w-4xl mx-auto">
          <div className="grid grid-cols-3 gap-3 md:gap-4">
            <button
              onClick={handleUndo}
              disabled={currentIndex === 0 || submitting}
              className="py-3 px-4 md:px-6 rounded-lg font-semibold transition-all disabled:opacity-50 disabled:cursor-not-allowed hover:bg-slate-100 text-slate-700"
            >
              ↶ Назад
            </button>

            <button
              onClick={handleSkip}
              disabled={currentIndex >= cardStack.length - 1 || submitting}
              className="py-3 px-4 md:px-6 rounded-lg font-semibold transition-all disabled:opacity-50 disabled:cursor-not-allowed hover:bg-slate-100 text-slate-700"
            >
              Пропустить
            </button>

            <button
              onClick={() => handleSwipe('right')}
              disabled={submitting}
              className="py-3 px-4 md:px-6 rounded-lg font-semibold bg-gradient-to-r from-green-500 to-emerald-500 text-white hover:shadow-lg transition-all active:scale-95 disabled:opacity-50"
            >
              Подходит ✓
            </button>
          </div>

          {/* Selected count */}
          <div className="text-center mt-4">
            <p className="text-sm text-slate-600">
              Выбрано: <span className="font-bold text-primary">{selectedCards.length}</span> карточек
            </p>
          </div>
        </div>
      </div>
    </div>
  )
}
