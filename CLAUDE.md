# NUTRINEST AI — Development Rules

## Project Context
NUTRINEST AI is an AI-powered personalized nutrition and fitness platform. This is a healthcare technology product processing sensitive health data — treat security, privacy, and clinical safety as core features, not afterthoughts.

## Technology Stack

**Frontend:** React 18, Vite, TypeScript, Tailwind CSS, shadcn/ui, React Router, TanStack Query, React Hook Form, Zod, Recharts, Lucide React

**Backend:** Python 3.11+, FastAPI, Pydantic, SQLAlchemy/Supabase client, REST APIs

**Database & Auth:** Supabase PostgreSQL, Supabase Auth, Row Level Security (RLS), Supabase Storage

**AI:** Configurable LLM provider via backend env vars, structured JSON responses via Pydantic

**Deployment:** Frontend → Vercel, Backend → Render, DB/Auth → Supabase, Version control → GitHub

## Core Development Principles

### 1. Clinical Safety First
- Never diagnose, prescribe, or claim cures
- All therapeutic recommendations require clinician-reviewed guidelines
- LLM is NOT the source of clinical truth — use versioned knowledge base
- Implement safety escalation for high-risk cases (kidney disease, diabetes on meds, pregnancy, severe allergies, eating disorders, multiple conditions)
- Missing data must be explicit, never fabricated

### 2. Data Traceability
- Every nutrient value must trace to its provider (USDA/Edamam/Indian dataset)
- Store: provider name, record ID, retrieval date, dataset version, measurement basis, license info
- Never silently combine conflicting provider values
- Keep missing nutrients distinct from zero

### 3. Security & Privacy
- Supabase service-role key: backend only, never in frontend
- All API credentials in backend env vars only
- Row Level Security on all user data tables
- No sensitive health data in logs
- Implement consent management for health data processing
- Design for Indian data protection requirements (DPDP Act)

### 4. Architecture
- Clean modular monorepo: `client/` (React), `server/` (FastAPI), `supabase/` (migrations/seed)
- Separate provider adapters: `base.py`, `usda.py`, `edamam.py`, `indian_food.py`
- Normalization modules for nutrients, units, serving sizes, recipe calculations
- Business logic in services, not route handlers

### 5. Testing & Quality
- Test after each major phase: unit, integration, frontend, backend, auth, RLS, nutrition calculations, AI validation, safety
- No fake data in production; handle missing API credentials gracefully
- Every feature must work end-to-end — no placeholder buttons, no mock responses

### 6. Documentation
Maintain: `README.md`, `CLAUDE.md`, `docs/architecture.md`, `docs/database.md`, `docs/api.md`, `docs/deployment.md`, `docs/security.md`, `docs/nutrition-data-sources.md`

## Phase Gates

**Phase 1 — Foundation:** Monorepo, frontend init, backend init, env config, Supabase, initial migrations, Git, docs

**Phase 2 — Frontend & Design System:** Landing page, auth pages, onboarding, dashboard, navigation, reusable components, responsive layouts

**Phase 3 — Backend & Database:** Auth verification, profile/health APIs, repositories, RLS policies, meal/activity APIs

**Phase 4 — Nutrition Data:** USDA provider, Edamam optional, Indian dataset import architecture, normalization, food search, nutrition lookup, caching

**Phase 5 — AI Recommendation Engine:** Clinical KB structure, safety validation, nutrition recommendation service, structured AI outputs, meal plan generation, recommendation auditing

**Phase 6 — Exercise & Assistant:** Exercise recommendations, activity logging, AI nutrition assistant, conversation history

**Phase 7 — Tracking & Analytics:** Meal tracking, nutrient tracking, weight tracking, progress charts (Recharts), weekly/monthly reports

**Phase 8 — Security & QA:** All tests, authorization tests, RLS verification, nutrition calculation tests, AI output validation, safety tests, performance/accessibility

**Phase 9 — Deployment:** Vercel config, Render config, Supabase production settings, production env vars, CORS, auth redirect URLs, deploy, verify live

## Code Style

- TypeScript: strict mode, proper types, no `any`
- Python: type hints, Pydantic models, modular services
- Naming: PascalCase components, camelCase functions, snake_case Python
- No unnecessary abstractions; keep code understandable
- Meaningful comments only for complex logic

## Environment Variables

**Backend (.env):** `USDA_API_KEY`, `EDAMAM_APP_ID`, `EDAMAM_APP_KEY`, `SUPABASE_URL`, `SUPABASE_ANON_KEY`, `SUPABASE_SERVICE_ROLE_KEY`, `AI_PROVIDER`, `AI_API_KEY`, `AI_MODEL`, `ENVIRONMENT`, `FRONTEND_URL`

**Frontend (.env):** `VITE_SUPABASE_URL`, `VITE_SUPABASE_ANON_KEY`, `VITE_API_BASE_URL`

Never commit `.env` files. Use `.env.example` as template.

## Key Files to Maintain

- `CLAUDE.md` — this file, update as project evolves
- `README.md` — setup, env vars, database migrations, API requirements, deployment
- `supabase/migrations/*.sql` — version-controlled migrations
- `docs/*.md` — architecture, database, API, deployment, security, nutrition sources