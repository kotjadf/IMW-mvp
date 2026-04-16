import React, { useState } from 'react'
import InvestProfileQuiz from './pages/InvestProfileQuiz'

type AppFlow = 'welcome' | 'invest_quiz'

export default function App() {
  const [flow, setFlow] = useState<AppFlow>('welcome')

  const renderFlow = () => {
    switch (flow) {
      case 'welcome':
        return (
          <WelcomePage 
            onStart={() => setFlow('invest_quiz')}
          />
        )
      case 'invest_quiz':
        return (
          <InvestProfileQuiz
            onComplete={() => setFlow('welcome')}
            onBack={() => setFlow('welcome')}
          />
        )
      default:
        return null
    }
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-50 to-slate-100">
      {renderFlow()}
    </div>
  )
}

function WelcomePage({ onStart }: { onStart: () => void }) {
  return (
    <div className="min-h-screen flex flex-col items-center justify-center p-4">
      <div className="max-w-md text-center">
        {/* Logo/Icon */}
        <div className="mb-8">
          <div className="w-16 h-16 bg-gradient-to-br from-primary to-secondary rounded-full flex items-center justify-center mx-auto mb-4">
            <svg className="w-8 h-8 text-white" fill="currentColor" viewBox="0 0 24 24">
              <path d="M12 2C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2zm0 18c-4.42 0-8-3.58-8-8s3.58-8 8-8 8 3.58 8 8-3.58 8-8 8zm0-12c-2.21 0-4 1.79-4 4s1.79 4 4 4 4-1.79 4-4-1.79-4-4-4z" />
            </svg>
          </div>
          <h1 className="text-4xl font-bold text-slate-900 mb-2">IWM</h1>
          <p className="text-slate-600 text-sm">Individual Wealth Manager</p>
        </div>

        {/* Main content */}
        <div className="mb-12">
          <h2 className="text-2xl font-bold text-slate-900 mb-4">Добро пожаловать!</h2>
          <p className="text-slate-600 mb-6">
            Ответьте на 15 вопросов и получите профиль инвестора с предложением портфеля из продуктов в базе.
          </p>
        </div>

        {/* Features */}
        <div className="space-y-4 mb-12">
          <Feature 
            icon="🧠"
            title="15 вопросов"
            description="Быстрое профилирование без лишних шагов"
          />
          <Feature
            icon="📊"
            title="Результат профиля"
            description="Риск, опыт, горизонт, ликвидность и капитал"
          />
          <Feature
            icon="💼"
            title="Портфель из БД"
            description="Аллокации по доступным продуктам каталога"
          />
        </div>

        {/* CTA Button */}
        <button
          onClick={onStart}
          className="w-full bg-gradient-to-r from-primary to-secondary text-white font-bold py-3 px-6 rounded-lg hover:shadow-lg transition-all duration-200 active:scale-95"
        >
          Начать 15 вопросов
        </button>
      </div>
    </div>
  )
}

function Feature({ icon, title, description }: { icon: string; title: string; description: string }) {
  return (
    <div className="flex items-start space-x-4">
      <div className="text-2xl">{icon}</div>
      <div className="text-left">
        <h3 className="font-semibold text-slate-900">{title}</h3>
        <p className="text-sm text-slate-600">{description}</p>
      </div>
    </div>
  )
}
