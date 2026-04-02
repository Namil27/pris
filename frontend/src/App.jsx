import { useEffect, useState } from 'react'
import {
  loginUser,
  registerUser,
  getUserProperties,
  createProperty,
  getPropertyReadings,
  createReading,
  getPropertyStats,
  createRecommendation,
  getRecommendations,
  createAssessment,
  getAssessments,
} from './api'

export default function App() {
  const [mode, setMode] = useState('login')
  const [user, setUser] = useState(null)
  const [properties, setProperties] = useState([])
  const [selectedProperty, setSelectedProperty] = useState(null)
  const [readings, setReadings] = useState([])
  const [stats, setStats] = useState(null)
  const [recommendations, setRecommendations] = useState([])
  const [assessments, setAssessments] = useState([])
  const [error, setError] = useState('')

  const [authForm, setAuthForm] = useState({
    name: '',
    email: '',
    password: '',
  })

  const [propertyForm, setPropertyForm] = useState({
    name: '',
    type: 'home',
    address: '',
    area_m2: '',
  })

  const [readingForm, setReadingForm] = useState({
    reading_date: '',
    consumption_kwh: '',
    cost: '',
    source_type: 'grid',
  })

  const [assessmentForm, setAssessmentForm] = useState({
    avg_monthly_kwh: '',
    installation_cost: '',
  })

  async function loadProperties(userId) {
    try {
      const data = await getUserProperties(userId)
      setProperties(data)
    } catch {
      setError('Не удалось загрузить объекты')
    }
  }

  async function loadPropertyData(propertyId) {
    try {
      const [readingsData, statsData, recommendationsData, assessmentsData] = await Promise.all([
        getPropertyReadings(propertyId),
        getPropertyStats(propertyId),
        getRecommendations(propertyId),
        getAssessments(propertyId),
      ])

      setReadings(readingsData)
      setStats(statsData)
      setRecommendations(recommendationsData)
      setAssessments(assessmentsData)
    } catch {
      setError('Не удалось загрузить данные объекта')
    }
  }

  useEffect(() => {
    if (selectedProperty) {
      loadPropertyData(selectedProperty.id)
    }
  }, [selectedProperty])

  async function handleAuthSubmit(e) {
    e.preventDefault()
    setError('')

    try {
      let data

      if (mode === 'login') {
        data = await loginUser({
          email: authForm.email,
          password: authForm.password,
        })
      } else {
        data = await registerUser(authForm)
      }

      setUser(data)
      await loadProperties(data.id)
    } catch {
      setError(mode === 'login' ? 'Ошибка входа' : 'Ошибка регистрации')
    }
  }

  async function handleCreateProperty(e) {
    e.preventDefault()
    setError('')

    try {
      await createProperty({
        user_id: user.id,
        name: propertyForm.name,
        type: propertyForm.type,
        address: propertyForm.address,
        area_m2: propertyForm.area_m2 ? Number(propertyForm.area_m2) : null,
      })

      setPropertyForm({
        name: '',
        type: 'home',
        address: '',
        area_m2: '',
      })

      await loadProperties(user.id)
    } catch {
      setError('Не удалось создать объект')
    }
  }

  async function handleCreateReading(e) {
    e.preventDefault()
    if (!selectedProperty) return
    setError('')

    try {
      await createReading({
        property_id: selectedProperty.id,
        reading_date: readingForm.reading_date,
        consumption_kwh: Number(readingForm.consumption_kwh),
        cost: readingForm.cost ? Number(readingForm.cost) : null,
        source_type: readingForm.source_type,
      })

      setReadingForm({
        reading_date: '',
        consumption_kwh: '',
        cost: '',
        source_type: 'grid',
      })

      await loadPropertyData(selectedProperty.id)
    } catch {
      setError('Не удалось добавить показание')
    }
  }

  async function handleGenerateRecommendation() {
    if (!selectedProperty) return
    setError('')

    try {
      await createRecommendation(selectedProperty.id)
      await loadPropertyData(selectedProperty.id)
    } catch {
      setError('Не удалось сгенерировать рекомендацию')
    }
  }

  async function handleCreateAssessment(e) {
    e.preventDefault()
    if (!selectedProperty) return
    setError('')

    try {
      await createAssessment({
        property_id: selectedProperty.id,
        avg_monthly_kwh: Number(assessmentForm.avg_monthly_kwh),
        installation_cost: Number(assessmentForm.installation_cost),
      })

      setAssessmentForm({
        avg_monthly_kwh: '',
        installation_cost: '',
      })

      await loadPropertyData(selectedProperty.id)
    } catch {
      setError('Не удалось создать расчет')
    }
  }

  if (!user) {
    return (
      <div className="container">
        <div className="card" style={{ maxWidth: 500, margin: '40px auto' }}>
          <h1>EnergyWise</h1>
          <p className="muted">Ультра-MVP фронтенд</p>

          <div style={{ display: 'flex', gap: 10, marginBottom: 16 }}>
            <button
              type="button"
              className={mode === 'login' ? '' : 'secondary'}
              onClick={() => setMode('login')}
            >
              Вход
            </button>
            <button
              type="button"
              className={mode === 'register' ? '' : 'secondary'}
              onClick={() => setMode('register')}
            >
              Регистрация
            </button>
          </div>

          <form onSubmit={handleAuthSubmit}>
            {mode === 'register' && (
              <input
                placeholder="Имя"
                value={authForm.name}
                onChange={(e) => setAuthForm({ ...authForm, name: e.target.value })}
              />
            )}

            <input
              placeholder="Email"
              value={authForm.email}
              onChange={(e) => setAuthForm({ ...authForm, email: e.target.value })}
            />

            <input
              type="password"
              placeholder="Пароль"
              value={authForm.password}
              onChange={(e) => setAuthForm({ ...authForm, password: e.target.value })}
            />

            <button type="submit">
              {mode === 'login' ? 'Войти' : 'Зарегистрироваться'}
            </button>
          </form>

          {error && <p style={{ color: 'crimson' }}>{error}</p>}
        </div>
      </div>
    )
  }

  return (
    <div className="container">
      <h1>EnergyWise</h1>
      <p className="muted">Пользователь: {user.name} ({user.email})</p>

      {error && <p style={{ color: 'crimson' }}>{error}</p>}

      <div className="grid">
        <div>
          <div className="card">
            <h2>Мои объекты</h2>

            <div className="list">
              {properties.map((property) => (
                <div key={property.id} className="item">
                  <strong>{property.name}</strong>
                  <div className="muted">
                    {property.type} · {property.address || 'Без адреса'}
                  </div>
                  <div style={{ marginTop: 10 }}>
                    <button onClick={() => setSelectedProperty(property)}>
                      Открыть
                    </button>
                  </div>
                </div>
              ))}
            </div>
          </div>

          <div className="card">
            <h2>Добавить объект</h2>

            <form onSubmit={handleCreateProperty}>
              <input
                placeholder="Название"
                value={propertyForm.name}
                onChange={(e) => setPropertyForm({ ...propertyForm, name: e.target.value })}
              />

              <select
                value={propertyForm.type}
                onChange={(e) => setPropertyForm({ ...propertyForm, type: e.target.value })}
              >
                <option value="home">home</option>
                <option value="business">business</option>
              </select>

              <input
                placeholder="Адрес"
                value={propertyForm.address}
                onChange={(e) => setPropertyForm({ ...propertyForm, address: e.target.value })}
              />

              <input
                placeholder="Площадь, м²"
                value={propertyForm.area_m2}
                onChange={(e) => setPropertyForm({ ...propertyForm, area_m2: e.target.value })}
              />

              <button type="submit">Создать объект</button>
            </form>
          </div>
        </div>

        <div>
          {!selectedProperty ? (
            <div className="card">
              <h2>Объект не выбран</h2>
              <p className="muted">Выбери объект слева</p>
            </div>
          ) : (
            <>
              <div className="card">
                <h2>{selectedProperty.name}</h2>
                <p className="muted">
                  {selectedProperty.type} · {selectedProperty.address || 'Без адреса'}
                </p>

                {stats && (
                  <div className="grid">
                    <div className="item">
                      <div className="muted">Общее потребление</div>
                      <div className="metric">{stats.total_kwh}</div>
                    </div>
                    <div className="item">
                      <div className="muted">Среднее потребление</div>
                      <div className="metric">{stats.avg_kwh}</div>
                    </div>
                    <div className="item">
                      <div className="muted">Общая стоимость</div>
                      <div className="metric">{stats.total_cost}</div>
                    </div>
                    <div className="item">
                      <div className="muted">Количество записей</div>
                      <div className="metric">{stats.readings_count}</div>
                    </div>
                  </div>
                )}
              </div>

              <div className="card">
                <h2>Добавить показание</h2>

                <form onSubmit={handleCreateReading}>
                  <input
                    type="date"
                    value={readingForm.reading_date}
                    onChange={(e) => setReadingForm({ ...readingForm, reading_date: e.target.value })}
                  />

                  <input
                    placeholder="Потребление kWh"
                    value={readingForm.consumption_kwh}
                    onChange={(e) => setReadingForm({ ...readingForm, consumption_kwh: e.target.value })}
                  />

                  <input
                    placeholder="Стоимость"
                    value={readingForm.cost}
                    onChange={(e) => setReadingForm({ ...readingForm, cost: e.target.value })}
                  />

                  <select
                    value={readingForm.source_type}
                    onChange={(e) => setReadingForm({ ...readingForm, source_type: e.target.value })}
                  >
                    <option value="grid">grid</option>
                    <option value="solar">solar</option>
                    <option value="mixed">mixed</option>
                  </select>

                  <button type="submit">Добавить</button>
                </form>
              </div>

              <div className="card">
                <h2>Рекомендации</h2>
                <button onClick={handleGenerateRecommendation}>
                  Сгенерировать рекомендацию
                </button>

                <div className="list" style={{ marginTop: 16 }}>
                  {recommendations.map((item) => (
                    <div key={item.id} className="item">
                      <strong>{item.summary}</strong>
                      <pre>{item.recommendations_text}</pre>
                      <div className="muted">
                        Экономия: {item.estimated_saving_percent ?? 0}%
                      </div>
                    </div>
                  ))}
                </div>
              </div>

              <div className="card">
                <h2>Расчет ВИЭ</h2>

                <form onSubmit={handleCreateAssessment}>
                  <input
                    placeholder="Среднее месячное потребление"
                    value={assessmentForm.avg_monthly_kwh}
                    onChange={(e) => setAssessmentForm({ ...assessmentForm, avg_monthly_kwh: e.target.value })}
                  />

                  <input
                    placeholder="Стоимость установки"
                    value={assessmentForm.installation_cost}
                    onChange={(e) => setAssessmentForm({ ...assessmentForm, installation_cost: e.target.value })}
                  />

                  <button type="submit">Рассчитать</button>
                </form>

                <div className="list" style={{ marginTop: 16 }}>
                  {assessments.map((item) => (
                    <div key={item.id} className="item">
                      <div>avg_monthly_kwh: {item.avg_monthly_kwh}</div>
                      <div>installation_cost: {item.installation_cost}</div>
                      <div>estimated_monthly_saving: {item.estimated_monthly_saving}</div>
                      <div>payback_months: {item.payback_months}</div>
                      <div className="muted">{item.llm_conclusion}</div>
                    </div>
                  ))}
                </div>
              </div>

              <div className="card">
                <h2>Показания</h2>
                <div className="list">
                  {readings.map((item) => (
                    <div key={item.id} className="item">
                      <div><strong>{item.reading_date}</strong></div>
                      <div>kWh: {item.consumption_kwh}</div>
                      <div>cost: {item.cost ?? '-'}</div>
                      <div>source: {item.source_type}</div>
                    </div>
                  ))}
                </div>
              </div>
            </>
          )}
        </div>
      </div>
    </div>
  )
}
