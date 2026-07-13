# FinanceFlow AI — Frontend

Frontend-only build for the FinanceFlow AI hackathon MVP. Built with **Vite + React 19 + TypeScript + Tailwind CSS v4**.

## Quick start

```bash
npm install
npm run dev       # http://localhost:5173
```

Log in with any email/password (mock auth accepts anything) or use the "Use demo credentials" button on the login page.

## How this is structured for backend integration

Every page reads data through **`src/services/api/*Service.ts`** — never directly from mock data or `fetch`. Each service function has this shape:

```ts
export async function getInvoices(): Promise<Invoice[]> {
  if (USE_MOCK) return delay(localInvoices, MOCK_DELAY_MS)
  const { data } = await apiClient.get('/invoices')   // <- real call, already written
  return data
}
```

**To connect the real backend**, your teammate doesn't need to touch any component or page — just:

1. Set `VITE_USE_MOCK=false` in `.env`
2. Set `VITE_API_BASE_URL` to the FastAPI base URL
3. Make sure response shapes match the TypeScript types in `src/types/index.ts` (these mirror the DB tables / API design in the project spec)

If the backend response shape differs slightly, adjust the `return data` line in the relevant service file — that's the only place that needs to change.

### Auth

JWT is expected as a Bearer token. `apiClient` (in `services/api/client.ts`) automatically attaches `Authorization: Bearer <token>` from `localStorage`, and redirects to `/login` on a 401.

### Endpoints already wired (per the original spec)

| Method | Path | Service function |
|---|---|---|
| POST | `/login` | `authService.login` |
| POST | `/register` | `authService.register` |
| POST | `/upload/invoice` | `invoiceService.uploadInvoice` (multipart) |
| POST | `/upload/receipt` | `receiptService.uploadReceipt` (multipart) |
| POST | `/upload/statement` | `statementService.uploadStatement` (multipart) |
| GET | `/dashboard` | `dashboardService.getDashboard` |
| GET | `/vendors` | `vendorService.getVendors` |
| GET | `/expenses` | `analyticsService.getExpenses` |
| POST | `/chat` | `chatService.sendChatMessage` |
| POST | `/generate-report` | `reportService.generateReport` |
| GET | `/analytics` | `analyticsService.getAnalytics` |

### Endpoints added beyond the original spec (needed for full page functionality — flag these to your backend teammate)

| Method | Path | Used by |
|---|---|---|
| GET | `/me` | Session restore on page load |
| GET | `/invoices`, `/receipts`, `/statements` | List pages |
| GET | `/transactions?statementId=` | Bank statement drill-down |
| GET | `/budgets` | Analytics → Budgets tab |
| GET | `/reports` | Reports page |
| GET | `/insights` | Dashboard AI insights panel |
| GET | `/notifications` | Topbar bell dropdown |
| GET | `/chat/threads` | AI Assistant history |

Exact request/response shapes are defined in `src/types/index.ts` — treat that file as the API contract.

## Design system

- Dark, glassmorphic "Modern SaaS" theme per the brief, with a fintech-specific identity: **teal** (`flow`) for growth/inflow, **violet** (`signal`) reserved for AI-only surfaces, **rose** (`ember`) for overdue/alerts.
- Space Grotesk for headings, Inter for body, IBM Plex Mono (tabular figures) for all financial numbers.
- All tokens live in `src/index.css` under `@theme` (Tailwind v4 CSS-based config) — change colors/fonts there, not in a `tailwind.config.js` (this project doesn't use one).

## Folder structure

```
src/
  components/
    ui/        - Button, Input, Badge, Card, Dialog, Tabs (design-system primitives)
    layout/     - Sidebar, Topbar, AppShell, ProtectedRoute
    shared/     - StatCard, PageHeader, EmptyState, FileDropzone
    charts/     - one component per dashboard/analytics chart (Recharts)
  pages/        - one folder per route (landing, auth, dashboard, invoices, receipts,
                  statements, analytics, reports, assistant, settings, misc)
  services/api/ - typed service layer + mock data (see above)
  context/      - AuthContext (session state)
  types/        - shared TS contracts (mirrors backend DB tables)
  lib/          - utils (currency/date formatting, className merge)
```

## Notes for your backend teammate

- Mock data lives entirely in `src/services/api/mockData.ts` — useful as a reference for realistic field values and volume.
- File uploads are already wired to send `multipart/form-data` with a `file` field — matches `POST /upload/invoice` etc. in the original spec.
- The AI Assistant page expects `POST /chat` to return a single assistant `ChatMessage`; `attachments` is optional and used to show a "related chart" chip (frontend renders these as static chips today — hook up specific chart data later if desired).
