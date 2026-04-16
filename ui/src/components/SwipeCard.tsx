import React, { useRef, useState } from 'react'

interface SwipeCardProps {
  card: {
    id: string
    label: string
    description: string
  }
  onSwipe: (direction: 'left' | 'right') => void
  isActive: boolean
}

export default function SwipeCard({ card, onSwipe, isActive }: SwipeCardProps) {
  const [isDragging, setIsDragging] = useState(false)
  const [dragX, setDragX] = useState(0)
  const [dragY, setDragY] = useState(0)
  const touchStartX = useRef(0)
  const touchStartY = useRef(0)

  const handleTouchStart = (e: React.TouchEvent) => {
    touchStartX.current = e.touches[0].clientX
    touchStartY.current = e.touches[0].clientY
    setIsDragging(true)
  }

  const handleTouchMove = (e: React.TouchEvent) => {
    if (!isActive) return
    
    const currentX = e.touches[0].clientX
    const currentY = e.touches[0].clientY
    
    const diffX = currentX - touchStartX.current
    const diffY = currentY - touchStartY.current
    
    // Only allow horizontal swipe if it's more horizontal than vertical
    if (Math.abs(diffX) > Math.abs(diffY)) {
      e.preventDefault()
      setDragX(diffX)
      setDragY(0)
    }
  }

  const handleTouchEnd = () => {
    setIsDragging(false)
    const threshold = 100

    if (dragX > threshold) {
      onSwipe('right')
      setDragX(0)
    } else if (dragX < -threshold) {
      onSwipe('left')
      setDragX(0)
    } else {
      setDragX(0)
    }
  }

  const handleMouseDown = (e: React.MouseEvent) => {
    touchStartX.current = e.clientX
    touchStartY.current = e.clientY
    setIsDragging(true)
  }

  const handleMouseMove = (e: React.MouseEvent) => {
    if (!isDragging || !isActive) return

    const currentX = e.clientX
    const diffX = currentX - touchStartX.current

    if (Math.abs(diffX) > Math.abs(currentX - touchStartY.current)) {
      setDragX(diffX)
    }
  }

  const handleMouseUp = () => {
    setIsDragging(false)
    const threshold = 100

    if (dragX > threshold) {
      onSwipe('right')
      setDragX(0)
    } else if (dragX < -threshold) {
      onSwipe('left')
      setDragX(0)
    } else {
      setDragX(0)
    }
  }

  if (!isActive && dragX === 0) {
    return null
  }

  const rotation = isDragging ? (dragX / 500) * 15 : 0
  const opacity = Math.max(0.5, 1 - Math.abs(dragX) / 500)

  return (
    <div
      className="absolute inset-0 flex items-center justify-center cursor-grab active:cursor-grabbing select-none"
      onTouchStart={handleTouchStart}
      onTouchMove={handleTouchMove}
      onTouchEnd={handleTouchEnd}
      onMouseDown={handleMouseDown}
      onMouseMove={handleMouseMove}
      onMouseUp={handleMouseUp}
      onMouseLeave={handleMouseUp}
    >
      <div
        className={`w-full max-w-sm mx-4 bg-white rounded-2xl shadow-xl p-8 transition-transform ${
          isActive ? 'block' : 'hidden'
        }`}
        style={{
          transform: `translateX(${dragX * 0.1}px) rotateZ(${rotation}deg)`,
          opacity: opacity,
          cursor: isDragging ? 'grabbing' : 'grab',
        }}
      >
        {/* Card header */}
        <div className="text-center mb-6">
          <h2 className="text-4xl mb-3">
            {['steady_builder', 'ambitious_grower', 'protective_planner', 'experienced_guide', 'active_creator', 'early_explorer', 'urban_settler'].includes(card.id)
              ? getEmojiForCard(card.id)
              : '🎯'}
          </h2>
          <h1 className="text-2xl font-bold text-slate-900">{card.label}</h1>
        </div>

        {/* Card description */}
        <p className="text-slate-600 text-center mb-8 leading-relaxed">
          {card.description}
        </p>

        {/* Swipe indicator */}
        <div className="flex justify-between items-center px-4 mb-6">
          <div className={`flex items-center space-x-2 transition-opacity ${dragX < -50 ? 'opacity-100' : 'opacity-30'}`}>
            <span className="text-2xl">👎</span>
            <span className="text-sm font-medium text-slate-600">Нет</span>
          </div>
          <div className="text-xs text-slate-400 font-medium">СВАЙПНИ</div>
          <div className={`flex items-center space-x-2 transition-opacity ${dragX > 50 ? 'opacity-100' : 'opacity-30'}`}>
            <span className="text-sm font-medium text-slate-600">Да</span>
            <span className="text-2xl">👍</span>
          </div>
        </div>

        {/* Drag progress bar */}
        <div className="w-full h-1 bg-slate-200 rounded-full overflow-hidden">
          <div
            className={`h-full transition-all ${dragX > 0 ? 'bg-green-500' : dragX < 0 ? 'bg-red-500' : 'bg-slate-200'}`}
            style={{
              width: `${50 + (dragX / 500) * 50}%`,
            }}
          ></div>
        </div>

        {/* Card attributes preview */}
        <div className="mt-8 pt-6 border-t border-slate-200">
          <p className="text-xs text-slate-500 uppercase tracking-wide mb-3">Подходит для:</p>
          <div className="flex flex-wrap gap-2">
            {getAttributeChips(card.id).map((attr) => (
              <span
                key={attr}
                className="inline-block bg-primary/10 text-primary text-xs px-3 py-1 rounded-full font-medium"
              >
                {attr}
              </span>
            ))}
          </div>
        </div>
      </div>
    </div>
  )
}

function getEmojiForCard(cardId: string): string {
  const emojiMap: Record<string, string> = {
    steady_builder: '🏗️',
    ambitious_grower: '📈',
    protective_planner: '🛡️',
    experienced_guide: '🎓',
    active_creator: '✨',
    early_explorer: '🚀',
    urban_settler: '🏙️',
  }
  return emojiMap[cardId] || '🎯'
}

function getAttributeChips(cardId: string): string[] {
  const chipMap: Record<string, string[]> = {
    steady_builder: ['Средний риск', 'Средний доход', 'Семья'],
    ambitious_grower: ['Высокий риск', 'Стабильный доход', 'Рост'],
    protective_planner: ['Низкий риск', 'Семья', 'Безопасность'],
    experienced_guide: ['Любой риск', 'Опыт', 'Знания'],
    active_creator: ['Предпринимательство', 'Высокий доход', 'Активность'],
    early_explorer: ['Новичок', 'Учится', 'Молодость'],
    urban_settler: ['Город', 'Мобильность', 'Связанность'],
  }
  return chipMap[cardId] || ['Профиль']
}
