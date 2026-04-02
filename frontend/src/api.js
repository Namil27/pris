const API_URL = 'http://127.0.0.1:8000'

export async function registerUser(data) {
  const response = await fetch(`${API_URL}/auth/register`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(data),
  })

  if (!response.ok) {
    throw new Error('Ошибка регистрации')
  }

  return response.json()
}

export async function loginUser(data) {
  const response = await fetch(`${API_URL}/auth/login`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(data),
  })

  if (!response.ok) {
    throw new Error('Ошибка входа')
  }

  return response.json()
}

export async function getUserProperties(userId) {
  const response = await fetch(`${API_URL}/users/${userId}/properties`)
  if (!response.ok) throw new Error('Не удалось получить объекты')
  return response.json()
}

export async function createProperty(data) {
  const response = await fetch(`${API_URL}/properties`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(data),
  })

  if (!response.ok) throw new Error('Не удалось создать объект')
  return response.json()
}

export async function getPropertyReadings(propertyId) {
  const response = await fetch(`${API_URL}/properties/${propertyId}/readings`)
  if (!response.ok) throw new Error('Не удалось получить показания')
  return response.json()
}

export async function createReading(data) {
  const response = await fetch(`${API_URL}/readings`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(data),
  })

  if (!response.ok) throw new Error('Не удалось добавить показание')
  return response.json()
}

export async function getPropertyStats(propertyId) {
  const response = await fetch(`${API_URL}/properties/${propertyId}/stats`)
  if (!response.ok) throw new Error('Не удалось получить статистику')
  return response.json()
}

export async function createRecommendation(propertyId) {
  const response = await fetch(`${API_URL}/recommendations`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ property_id: propertyId }),
  })

  if (!response.ok) throw new Error('Не удалось создать рекомендацию')
  return response.json()
}

export async function getRecommendations(propertyId) {
  const response = await fetch(`${API_URL}/properties/${propertyId}/recommendations`)
  if (!response.ok) throw new Error('Не удалось получить рекомендации')
  return response.json()
}

export async function createAssessment(data) {
  const response = await fetch(`${API_URL}/renewable-assessments`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(data),
  })

  if (!response.ok) throw new Error('Не удалось создать расчет')
  return response.json()
}

export async function getAssessments(propertyId) {
  const response = await fetch(`${API_URL}/properties/${propertyId}/renewable-assessments`)
  if (!response.ok) throw new Error('Не удалось получить расчеты')
  return response.json()
}
