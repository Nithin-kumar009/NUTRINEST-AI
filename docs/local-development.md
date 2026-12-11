# NUTRINEST AI Local Development Guide

## Overview

This guide explains how to set up and run the NUTRINEST AI application locally with the frontend (React + Vite), backend (FastAPI), and database (Supabase PostgreSQL) properly connected.

## Prerequisites

- Node.js 18+ and npm
- Python 3.11+
- Supabase account (free tier available at [supabase.com](https://supabase.com))
- Git

## Project Structure

```
nutrinest-ai/
├── client/                 # React + Vite frontend
│   ├── src/
│   │   ├── services/api.ts     # Frontend API client
│   │   ├── context/AuthContext.tsx  # Supabase auth context
│   │   ├── hooks/useProfile.ts    # Profile data hook
│   │   └── pages/DashboardPage.tsx # Dashboard with real data
│   └── package.json
├── server/                 # FastAPI backend
│   ├── app/
│   │   ├── api/               # API routes
│   │   ├── core/              # Config, database
│   │   ├── schemas/           # Pydantic models
│   │   └── services/          # Business logic
│   ├── requirements.txt
│   └── .env.example
├── supabase/
│   └── migrations/          # SQL migrations
└── docs/
    └── local-development.md
```

## Environment Variables

### Frontend (`client/.env`)

Create `client/.env` from `client/.env.example`:

```env
# Supabase Configuration
VITE_SUPABASE_URL=https://your-project.supabase.co
VITE_SUPABASE_ANON_KEY=your-anon-key

# API Configuration
VITE_API_BASE_URL=http://localhost:8000

# Optional: Feature Flags
VITE_ENABLE_CHAT=true
VITE_ENABLE_MEAL_GENERATION=true
```

### Backend (`server/.env`)

Create `server/.env` from `server/.env.example`:

```env
# Supabase
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_ANON_KEY=your-anon-key
SUPABASE_SERVICE_ROLE_KEY=your-service-role-key

# USDA FoodData Central
USDA_API_KEY=your-usda-api-key

# Edamam (optional)
EDAMAM_APP_ID=your-edamam-app-id
EDAMAM_APP_KEY=your-edamam-app-key

# AI Provider
AI_PROVIDER=openai
AI_API_KEY=your-openai-api-key
AI_MODEL=gpt-4o

# Application
ENVIRONMENT=development
FRONTEND_URL=http://localhost:5173
API_HOST=0.0.0.0
API_PORT=8000

# Security
SECRET_KEY=your-secret-key-min-32-chars
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
```

## Supabase Setup

1. **Create a Supabase Project**
   - Go to [supabase.com](https://supabase.com) and create a new project
   - Choose a region close to your users (e.g., "Singapore" for Asia)
   - Save the project URL and API keys

2. **Run Migrations**
   - In Supabase Dashboard, go to **SQL Editor**
   - Run the migrations in order:
     1. `supabase/migrations/20240101000000_initial_schema.sql`
     2. `supabase/migrations/20240101000001_rls_policies.sql`
   - Verify tables are created: `profiles`, `user_health_conditions`, `allergies`, `dietary_preferences`, `food_items`, `meal_plans`, `meal_plan_items`, `activity_logs`, `weight_logs`, `chat_conversations`, `chat_messages`, `recommendation_audits`, `user_consents`

3. **Configure Authentication**
   - In **Authentication > Settings**, enable Email provider
   - Set **Site URL** to `http://localhost:5173`
   - Add **Redirect URLs**: `http://localhost:5173/auth/callback`
   - Disable **Confirm email** for local development (optional)

4. **Configure CORS**
   - In **Settings > API**, ensure the anon key is accessible
   - The service role key should be kept secret (backend only)

## Running Locally

### Terminal 1: Backend

```bash
cd server
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
# Edit .env with your Supabase credentials
uvicorn app.main:app --reload --port 8000
```

Backend will be available at:
- API: http://localhost:8000
- Docs: http://localhost:8000/docs

### Terminal 2: Frontend

```bash
cd client
npm install
cp .env.example .env
# Edit .env with your Supabase credentials
npm run dev
```

Frontend will be available at: http://localhost:5173

## Testing the Integration

### 1. Health Check

```bash
curl http://localhost:8000/health
# Expected: {"status":"healthy","environment":"development"}
```

### 2. Start Both Servers

1. Start backend: `uvicorn app.main:app --reload --port 8000`
2. Start frontend: `npm run dev`
3. Open http://localhost:5173

### 3. Test Authentication Flow

1. **Register**: Go to http://localhost:5173/register
   - Fill in email, password, full name
   - Submit → should redirect to dashboard

2. **Login**: Go to http://localhost:5173/login
   - Use registered credentials
   - Submit → should redirect to dashboard with user profile

3. **Verify Token Usage**
   - Open browser DevTools > Network
   - Navigate to dashboard
   - Check requests to `/api/profile/` have `Authorization: Bearer <token>` header

### 3. Test Profile API

```bash
# Get current user (requires auth token)
curl -H "Authorization: Bearer <token>" http://localhost:8000/api/auth/me

# Get profile (requires auth token)
curl -H "Authorization: Bearer <token>" http://localhost:8000/api/profile/

# Create profile
curl -X POST http://localhost:8000/api/profile/ \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{"full_name":"Test User","height_cm":175,"weight_kg":70,"activity_level":"moderately_active"}'

# Update profile
curl -X PUT http://localhost:8000/api/profile/ \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{"weight_kg":72}'
```

### 4. Test Profile Ownership

1. Create two users (User A and User B)
2. Log in as User A, create a profile
3. Copy User A's profile ID
4. Log in as User B
5. Try to access User A's profile:
   ```bash
   curl -H "Authorization: Bearer <user_b_token>" \
     http://localhost:8000/api/profile/
   ```
   Should return User B's profile (not User A's)

### 5. CORS Verification

Check browser DevTools > Network when loading frontend:
- Requests to `http://localhost:8000/api/...` should have `Origin: http://localhost:5173`
- Response should include `Access-Control-Allow-Origin: http://localhost:5173`
- No CORS errors in console

## Troubleshooting

### CORS Errors

**Error**: `Access to fetch at 'http://localhost:8000/api/...' from origin 'http://localhost:5173' has been blocked by CORS policy`

**Solutions**:
1. Check `FRONTEND_URL` in `server/.env` includes `http://localhost:5173`
2. Verify `cors_origins` in `server/app/core/config.py` includes `http://localhost:5173`
3. Ensure `allow_credentials=True` in CORS middleware

### Authentication Errors

**Error**: `401 Unauthorized` on all API calls

**Solutions**:
1. Verify `VITE_SUPABASE_URL` and `VITE_SUPABASE_ANON_KEY` in `client/.env`
2. Check Supabase project URL and anon key are correct
3. Verify Supabase project is active (not paused)
4. Check browser DevTools > Application > LocalStorage for `supabase.auth.token`

**Error**: `Invalid or expired token`

**Solutions**:
1. Token may have expired (default 1 hour). Log out and log in again.
2. Check system clock is synchronized
3. Verify `SUPABASE_ANON_KEY` in backend `.env` matches Supabase project

### Profile API Errors

**Error**: `404 Profile not found`

**Solutions**:
1. Create profile first using `POST /api/profile/`
2. Check user is authenticated (has valid token)

**Error**: `409 Profile already exists`

**Solutions**:
1. User already has a profile - use PUT to update instead of POST

**Error**: `400 Profile creation failed`

**Solutions**:
1. Check Supabase service role key is correct in backend `.env`
2. Check Supabase table `profiles` exists and has correct RLS policies

### Database Errors

**Error**: `relation "profiles" does not exist`

**Solutions**:
1. Run migrations in Supabase SQL Editor
2. Check table names match exactly (case-sensitive in PostgreSQL)

**Error**: `permission denied for table profiles`

**Solutions**:
1. Run RLS policies migration (`20240101000001_rls_policies.sql`)
2. Verify policies allow authenticated users to access their own data

### Supabase Connection Issues

**Error**: `Failed to fetch` or network errors

**Solutions**:
1. Check Supabase project is not paused (free tier pauses after 1 week of inactivity)
2. Verify `SUPABASE_URL` format: `https://<project-ref>.supabase.co`
3. Check network/firewall allows connections to Supabase

## Running Tests

### Backend Tests

```bash
cd server
export SUPABASE_URL="https://your-project.supabase.co"
export SUPABASE_ANON_KEY="your-anon-key"
export SUPABASE_SERVICE_ROLE_KEY="your-service-role-key"
export SECRET_KEY="your-secret-key"
python -m pytest tests/ -v
```

### Frontend Type Check

```bash
cd client
npx tsc --noEmit
```

### Frontend Build

```bash
cd client
npm run build
```

### Full Test Suite

```bash
# Backend
cd server && python -m pytest tests/ -v

# Frontend type check
cd client && npx tsc --noEmit

# Frontend build
cd client && npm run build
```

## Development Workflow

1. **Start servers**: Run both backend and frontend in separate terminals
2. **Make changes**: Edit code in `client/src/` or `server/app/`
3. **Hot reload**: Both servers support hot reload
4. **Run tests**: Execute tests before committing
5. **Commit**: `git add -A && git commit -m "Description"`

## Production Deployment

### Frontend (Vercel)
1. Connect GitHub repo to Vercel
2. Add environment variables in Vercel dashboard
3. Deploy

### Backend (Render/Railway/Fly.io)
1. Connect GitHub repo
2. Set environment variables
3. Set build command: `pip install -r requirements.txt`
4. Set start command: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`

### Database (Supabase)
- Already configured if you followed setup
- For production, enable email confirmation
- Set up custom SMTP for emails

## Useful Commands

```bash
# Backend
cd server
source venv/bin/activate
uvicorn app.main:app --reload --port 8000

# Frontend
cd client
npm run dev

# Type check
cd client && npx tsc --noEmit

# Build
cd client && npm run build

# Backend tests
cd server && python -m pytest tests/ -v

# Type check
cd client && npx tsc --noEmit

# Lint
cd client && npm run lint

# Format
cd client && npm run format
```

## Key Files Reference

| File | Purpose |
|------|---------|
| `client/src/services/api.ts` | Frontend API client |
| `client/src/context/AuthContext.tsx` | Supabase auth state |
| `client/src/hooks/useProfile.ts` | Profile data hook |
| `server/app/api/auth.py` | Auth endpoints |
| `server/app/api/profile.py` | Profile CRUD |
| `server/app/api/auth.py` | `get_current_user` dependency |
| `server/app/core/config.py` | Settings & CORS |
| `supabase/migrations/*.sql` | Database schema |

## Next Steps

After local development works:
1. Set up production Supabase project
2. Configure Vercel for frontend
3. Configure Render/Railway for backend
4. Set up custom domain
5. Enable Supabase email confirmation
6. Set up monitoring (Sentry, LogRocket)

---

## Support

For issues:
1. Check this troubleshooting guide
2. Check Supabase status page
3. Check browser DevTools Network tab
4. Check backend logs (`uvicorn` output)