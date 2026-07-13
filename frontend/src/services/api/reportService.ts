import { apiClient, delay } from './client'
import { USE_MOCK, MOCK_DELAY_MS } from './config'
import { mockReports } from './mockData'
import type { Report } from '@/types'

let localReports = [...mockReports]
let backendReportsSeeded = false

// Shape of GET /reports/dashboard (schemas/report.py ReportResponse).
interface BackendReport {
  generated_at: string
  dashboard: Record<string, unknown>
  financial_health: Record<string, unknown>
}

function currentYearRange() {
  const year = new Date().getFullYear()
  return { start: `${year}-01-01`, end: `${year}-12-31` }
}

export async function getReports(): Promise<Report[]> {
  if (USE_MOCK) return delay(localReports, MOCK_DELAY_MS)

  // The backend computes a report on demand (GET /reports/dashboard) rather
  // than persisting a history of named reports, so there's nothing to list
  // until the user generates one. We seed a single "current" entry the first
  // time this loads so the page isn't empty, then track further generations
  // locally for the rest of the session.
  if (!backendReportsSeeded) {
    backendReportsSeeded = true
    try {
      const { data } = await apiClient.get<BackendReport>('/reports/dashboard')
      const { start, end } = currentYearRange()
      localReports = [
        {
          id: 'current_dashboard_report',
          title: `Dashboard Report – ${new Date(data.generated_at).getFullYear()}`,
          periodStart: start,
          periodEnd: end,
          generatedAt: data.generated_at,
          fileSizeKb: 0,
          status: 'ready',
        },
      ]
    } catch {
      localReports = []
    }
  }
  return localReports
}

export async function generateReport(title: string, periodStart: string, periodEnd: string): Promise<Report> {
  if (USE_MOCK) {
    const report: Report = {
      id: `rep_${Date.now()}`,
      title,
      periodStart,
      periodEnd,
      generatedAt: new Date().toISOString(),
      fileSizeKb: 0,
      status: 'generating',
    }
    localReports = [report, ...localReports]
    return delay(report, MOCK_DELAY_MS)
  }
  // Real backend: GET /pdf-reports/dashboard streams a PDF built from the
  // current dashboard + financial-health data. There's no endpoint to
  // generate a report scoped to a custom title/period, so we use the
  // user-provided title/period purely as display metadata and trigger a
  // real PDF download of the current dashboard report.
  const response = await apiClient.get('/pdf-reports/dashboard', { responseType: 'blob' })
  const blob = response.data as Blob
  const report: Report = {
    id: `rep_${Date.now()}`,
    title,
    periodStart,
    periodEnd,
    generatedAt: new Date().toISOString(),
    fileSizeKb: Math.round(blob.size / 1024),
    status: 'ready',
  }
  localReports = [report, ...localReports]
  triggerBlobDownload(blob, 'finance_report.pdf')
  return report
}

export async function downloadReportPdf(): Promise<void> {
  if (USE_MOCK) return
  const response = await apiClient.get('/pdf-reports/dashboard', { responseType: 'blob' })
  triggerBlobDownload(response.data as Blob, 'finance_report.pdf')
}

function triggerBlobDownload(blob: Blob, filename: string) {
  const url = URL.createObjectURL(blob)
  const link = document.createElement('a')
  link.href = url
  link.download = filename
  document.body.appendChild(link)
  link.click()
  link.remove()
  URL.revokeObjectURL(url)
}
