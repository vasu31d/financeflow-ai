// Toggle this (or set VITE_USE_MOCK=false in .env) once the backend is ready.
// Every service function checks USE_MOCK and either resolves from mockData
// or calls the real endpoint through apiClient — nothing else needs to change.
export const USE_MOCK = import.meta.env.VITE_USE_MOCK !== 'false'

// NOTE: the FastAPI backend mounts routers directly (e.g. /auth, /invoices),
// it does not use an "/api" prefix. Keep this in sync with backend/main.py.
export const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000'

// Simulated network latency so loading states are visible during mock development.
export const MOCK_DELAY_MS = 450

export const ACCESS_TOKEN_KEY = 'financeflow_access_token'
export const REFRESH_TOKEN_KEY = 'financeflow_refresh_token'
