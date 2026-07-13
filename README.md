# FinanceFlow — integrated project

This is `financeflow-frontend` (React + Vite) and `financeflow-ai` (FastAPI) wired
together into one working full-stack app. Both were built somewhat independently —
the frontend's service layer targeted a spec (`/login`, `/dashboard`, `/expenses`,
etc.) that the backend never actually implemented (it exposes `/auth/login`,
`/analytics/dashboard`, etc. instead), and the two sides used different field
naming/shapes throughout. This integration rewrites the frontend's API service
layer to call the backend's real routes and translate its response shapes into
what the UI components expect. Verified end-to-end (build + a live register →
login → profile → dashboard round trip) before packaging.

## Run it

**Backend** (Python 3.10+):
```bash
cd backend
python -m venv venv
source venv/bin/activate   # venv\Scripts\activate on Windows
pip install -r requirements.txt
cp .env.example .env       # then fill in SECRET_KEY and SARVAM_API_KEY, see below
uvicorn main:app --reload  # http://localhost:8000, docs at /docs
```
No Postgres running? `database/connection.py` automatically falls back to a
local SQLite file, so the app works out of the box.

**Frontend** (Node 18+):
```bash
cd frontend
npm install
npm run dev   # http://localhost:5173
```
`.env` is already set to `VITE_USE_MOCK=false` and `VITE_API_BASE_URL=http://localhost:8000`.

## What was fixed to make the two sides talk

- **Base URL**: frontend was pointed at `http://localhost:8000/api`, but the
  backend mounts routers with no `/api` prefix (`/auth`, `/invoices`, ...).
  Fixed in `frontend/src/services/api/config.ts`.
- **Every service file rewritten** (`authService`, `invoiceService`,
  `receiptService`, `statementService`, `dashboardService`, `analyticsService`,
  `vendorService`, `insightsService`, `reportService`) to call the real
  endpoints and map snake_case backend fields to the camelCase shapes the UI
  components expect. `USE_MOCK=true` still works if you want to run the UI
  without a backend.
- **Auth flow**: backend's `/auth/login` returns tokens only (no user object),
  and `/auth/register` returns a user only (no tokens) — the frontend now
  chains `register → login → GET /auth/profile` to get both.
- **CORS**: was `allow_origins=["*"]` with credentials enabled (browsers won't
  honor that combination for cookie/auth-header requests reliably); scoped to
  the actual Vite dev origins in `backend/main.py`.

## Known gaps (backend doesn't have these endpoints yet)

- **AI Assistant chat** (`AIAssistantPage`) — there's no `/chat` route on the
  backend at all, only a one-shot `/financial-ai/summary`. This still runs on
  simulated responses (`chatService.ts`) rather than erroring; wire it up to a
  real endpoint when one exists.
- **Vendors** — no `/vendors` resource with spend history; `vendorService.ts`
  derives a partial list from `/analytics/vendor-spending` (name + total spend
  only — invoice count, average invoice, last invoice date aren't tracked by
  the backend yet).
- **Notifications** — no backend route; still mocked.
- **Reports** — the backend computes one report on demand
  (`GET /reports/dashboard`, `GET /pdf-reports/dashboard`) rather than storing
  a history of named reports. `reportService.ts` seeds the list from that one
  live report and appends a real, working PDF download each time you
  "generate" — the title/date range you type in are used as display labels
  only, since the backend doesn't accept custom report parameters yet.

## Security notes — please read before deploying

1. **A live `SARVAM_API_KEY` was hardcoded** both in `backend/.env` and as a
   default value in `backend/core/config.py`. It's been removed from
   `config.py` (default is now empty) and `.env.example` is a clean template,
   but the original key was already exposed in the files you shared. **Rotate
   that key** before using this anywhere beyond local testing.
2. Same for `SECRET_KEY` (JWT signing key) — it was hardcoded as a source
   default too. Generate your own: `python -c "import secrets; print(secrets.token_hex(32))"`.
3. **A `powershell.exe` binary (~450KB) was sitting in the backend project
   root** — not a normal part of a Python/FastAPI project. It has been removed
   from this package rather than executed or inspected further. If you didn't
   put it there intentionally, I'd treat its presence in the original zip as
   suspicious and scan the original file before running anything from it.
4. `backend/main.py` used to `print()` the AI API key to stdout/logs on every
   startup — removed.
5. Added `.gitignore` entries so `.env`, `venv/`, `uploads/`, and `*.db` don't
   end up committed.

## Housekeeping also done

- Excluded `node_modules/`, `venv/`, `__pycache__/`, `.pytest_cache/`, and
  local `.db` files from this package — regenerate them with
  `npm install` / `pip install -r requirements.txt`.
- `backend/services/Duplicate detection service · PY` (an orphaned, oddly
  named file with a Unicode middle-dot in the filename, unused by any route)
  was renamed to `backend/services/duplicate_detection_service.py`. It's not
  wired into `main.py` — the currently active duplicate-check endpoint
  (`POST /invoices/check-duplicate`) uses simpler logic already inside
  `invoice_service.py`. Left in place in case you want to swap it in.
