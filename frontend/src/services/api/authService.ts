import { apiClient, delay } from './client'
import { USE_MOCK, MOCK_DELAY_MS, ACCESS_TOKEN_KEY, REFRESH_TOKEN_KEY } from './config'
import { mockUser } from './mockData'
import type { LoginPayload, RegisterPayload, User, AuthTokens } from '@/types'

// Shape returned by the FastAPI backend's UserResponse schema (schemas/schemas.py).
interface BackendUser {
  id: string
  email: string
  full_name: string
  role: string
  created_at: string
  updated_at: string
}

function mapUser(u: BackendUser): User {
  return {
    id: u.id,
    name: u.full_name,
    email: u.email,
    // The backend has no subscription/plan concept yet — default to 'free'.
    plan: 'free',
    createdAt: u.created_at,
  }
}

function storeTokens(tokens: AuthTokens) {
  localStorage.setItem(ACCESS_TOKEN_KEY, tokens.accessToken)
  if (tokens.refreshToken) localStorage.setItem(REFRESH_TOKEN_KEY, tokens.refreshToken)
}

export async function login(payload: LoginPayload): Promise<{ user: User; tokens: AuthTokens }> {
  if (USE_MOCK) {
    if (!payload.email || !payload.password) {
      throw new Error('Email and password are required.')
    }
    const tokens = { accessToken: 'mock_' + btoa(payload.email) }
    storeTokens(tokens)
    return delay({ user: { ...mockUser, email: payload.email }, tokens }, MOCK_DELAY_MS)
  }
  // Real backend: POST /auth/login -> { access_token, refresh_token, token_type, role }
  const { data } = await apiClient.post('/auth/login', payload)
  const tokens: AuthTokens = { accessToken: data.access_token, refreshToken: data.refresh_token }
  storeTokens(tokens)
  // The login response doesn't include the user profile, so fetch it separately.
  const user = await getCurrentUser()
  return { user: user as User, tokens }
}

export async function register(payload: RegisterPayload): Promise<{ user: User; tokens: AuthTokens }> {
  if (USE_MOCK) {
    const tokens = { accessToken: 'mock_' + btoa(payload.email) }
    storeTokens(tokens)
    return delay({ user: { ...mockUser, name: payload.name, email: payload.email }, tokens }, MOCK_DELAY_MS)
  }
  // Real backend: POST /auth/register -> UserResponse (no tokens issued on register),
  // so we immediately log in with the same credentials to obtain an access token.
  await apiClient.post('/auth/register', {
    email: payload.email,
    full_name: payload.name,
    password: payload.password,
  })
  return login({ email: payload.email, password: payload.password })
}

export function logout() {
  localStorage.removeItem(ACCESS_TOKEN_KEY)
  localStorage.removeItem(REFRESH_TOKEN_KEY)
}

export async function getCurrentUser(): Promise<User | null> {
  const token = localStorage.getItem(ACCESS_TOKEN_KEY)
  if (!token) return null
  if (USE_MOCK) return delay(mockUser, 200)
  // Real backend: GET /auth/profile
  try {
    const { data } = await apiClient.get<BackendUser>('/auth/profile')
    return mapUser(data)
  } catch {
    // Invalid/expired token — treat as logged out rather than throwing on app load.
    logout()
    return null
  }
}
