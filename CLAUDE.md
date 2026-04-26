# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Running the Server

```bash
# Activate the virtual environment first
source venv/Scripts/activate  # Windows (bash)

# Start the development server
uvicorn main:app --reload

# Interactive API docs available at:
# http://localhost:8000/docs
```

## Environment Setup

Requires a `.env` file at the project root:
```
DATABASE_URL=postgresql://postgres:<password>@localhost:5432/pfe_db
SECRET_KEY=<your_secret_key>
```

The app auto-creates tables and seeds roles (admin/doctor/secretary) and a default test user (`test@example.com` / `password123`) on first startup via the `lifespan` handler in `main.py`.

To seed roles manually: `python seed_roles.py`

> **Note:** `models.py` at the project root is a legacy file superseded by `app/models/`.

## Architecture Overview

FastAPI application backed by **PostgreSQL** only. All data (users, patients, analyses) lives server-side.

- `app/database/session.py` — SQLAlchemy engine, `SessionLocal`, `Base`, and `get_db` dependency
- `app/models/user.py` — `Role` and `User` ORM models (UUID PKs, `medecin_id` FK for doctor-secretary link)
- `app/models/patient.py` — `Patient` and `Analyse` ORM models; one patient has many analyses
- `app/core/security.py` — JWT creation/decoding (HS256), PBKDF2 password hashing
- `app/core/dependencies.py` — `get_current_user` and `require_role(*roles)` FastAPI dependency factories

### Request Flow
```
HTTP Request
  → FastAPI router (app/routers/)
  → get_current_user dependency (JWT validation → DB lookup)
  → require_role() if admin-only route
  → Business logic / ORM queries
  → Pydantic schema response
```

### Web Diagnostic Flow
```
POST /patients          → create patient record, receive patient_id
POST /diagnostics/analyze  (with patient_id) → run analysis, saved to analyses table
POST /reports/generate  → send diagnostic result, download PDF
```

## RBAC System

Three roles seeded at startup (IDs are fixed):
- `1` = **admin** — full access including `/admin/*` routes
- `2` = **doctor** — can create patients and run diagnostics
- `3` = **secretary** — linked to a doctor via `User.medecin_id`; all actions are attributed to that doctor

Secretary-doctor linking: when a secretary calls `/diagnostics/analyze` or `/patients`, the `medecin_id` used is `current_user.medecin_id`. Secretaries without a linked doctor are blocked.

Admin-created accounts have `must_change_password=True`. The `/auth/me/change-password` endpoint clears this flag.

## Key Routers

| Prefix | File | Auth |
|--------|------|------|
| `/auth` | `app/routers/auth.py` | Public (login/refresh) or Bearer |
| `/patients` | `app/routers/patients.py` | Bearer (any authenticated user) |
| `/diagnostics` | `app/routers/diagnostics.py` | Bearer (any authenticated user) |
| `/admin` | `app/routers/admin.py` | Bearer + `require_role("admin")` |
| `/reports` | `app/routers/reports.py` | Bearer |

## Patient & Analysis Models (`app/models/patient.py`)

- `Patient` — stores demographic info (nom, prenom, date_naissance, sexe, poids, taille, origine_ethnique). Scoped to a `medecin_id`.
- `Analyse` — stores the full result of one diagnostic run: `niveau_risque`, `dfg_calcule`, `recommandations_json`, `resultat_json`. Linked to both `patient_id` and `medecin_id`.

`POST /patients/{id}/analyses` returns the full history of analyses for a patient.

## Patient Analysis (`/diagnostics/analyze`)

Accepts a `PatientCreate` payload (`app/schemas/identity.py`) with an optional `patient_id: UUID`. When provided, the analysis result is persisted to the `analyses` table and the response includes `analyse_id`.

Medical computation:
- **DFG** via CKD-EPI formula (`calculer_dfg_ckd_epi`) — creatinine converted from µmol/L → mg/dL via `app/utils/conversions.py`
- Risk: diabetic, DFG < 60, or coronary disease → `"TRÈS ÉLEVÉ (Pathologie classante)"`, otherwise `"Calculé via SCORE2"`

`app/utils/conversions.py` has all medical unit conversion functions (creatinine, cholesterol, glucose, calcium, urea, uric acid, albuminuria, TSH).

## PDF Reports

`app/services/pdf_service.py` uses `fpdf2` to generate reports saved to the `reports/` directory. The file is returned as a download via `FileResponse` — no auto-printing. Call `POST /reports/generate` with `nom_complet`, optional `date_naissance`, and the full `diagnostic_result` dict from `/diagnostics/analyze`.
