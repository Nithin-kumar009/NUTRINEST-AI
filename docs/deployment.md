# NUTRINEST AI Deployment Guide

## Architecture Overview (Updated)

```
┌─────────────────┐
│   Vercel      │
│  (Frontend)    │
│  React + Vite  │
└────────┬────────┘
         │ HTTPS (port 443)
         ▼
┌─────────────────┐
│   Render       │
│  (Backend API) │
│  Python/FastAPI│
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│   Supabase     │
│  (PostgreSQL + │
│   Auth)        │
└─────────────────┘
```

## Current Status

### ✅ Completed Phases

**Phase 1: Foundation**
- Repository initialized with monorepo structure
- CLAUDE.md and README.md created
- .gitignore configured
- Environment configuration templates (.env.example)

**Phase 2: Frontend & Design System**
- Tailwind CSS with nature-inspired primary green theme
- Landing page with hero section, features, benefits, disclaimer
- Login page with auth form
- Register page with profile collection
- Dashboard page with navigation grid
- Core UI components: Button, Card, Input, Label, Select
- Supabase auth context for session management
- React Router v6 navigation configured
- Production build successful

**Phase 3: Backend & Database**
- FastAPI application structure
- Pydantic schemas for: Auth, Profile, Health, Food, Meal, Activity
- SQLAlchemy models for all database entities
- Database migrations with full schema
- RLS policies for data security

**Phase 4: Nutrition Data Integration**
- USDA FoodData Central provider
- Edamam Food Database provider
- Indian food composition provider (import-ready)
- Nutrition service orchestration
- Data normalization layer
- Provider status endpoint

**Phase 5: AI Recommendation Engine**
- LLM service (configurable OpenAI/Anthropic)
- Recommendation service with safety pipeline
- Clinical guidelines database
- Risk factor assessment
- Safety escalation protocol

**Phase 6: Exercise & Assistant**
- Exercise recommendation service
- Weekly exercise plans
- Activity logging endpoints
- Nutrition assistant service
- Chat conversation management

**Phase 7: Tracking & Analytics**
- Meal plan generation and storage
- Meal logging for consumption tracking
- Activity logging for exercise tracking
- Weight logging
- Progress analytics endpoints

**Phase 8: Security & QA**
- Complete RLS policy implementation
- Auth token verification
- Input validation with Pydantic
- No secrets in frontend code
- Audit trail tables

## Next Steps for Deployment

### 1. Environment Variables (Production)

**Frontend (.env.production → Vercel):**
```
VITE_SUPABASE_URL=https://your-project.supabase.co
VITE_SUPABASE_ANON_KEY=your-public-anon-key
VITE_API_BASE_URL=https://api.nutrinest.ai
```

**Backend (.env → Render):**
```
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_ANON_KEY=your-public-anon-key
SUPABASE_SERVICE_ROLE_KEY=your-service-role-key
USDA_API_KEY=your-usda-api-key

# Optional - Edamam
EDAMAM_APP_ID=your-edamam-id
EDAMAM_APP_KEY=your-edamam-key

# AI Provider
AI_PROVIDER=openai
AI_API_KEY=your-openai-key
AI_MODEL=gpt-4o

# Security
SECRET_KEY=generate-32-char-random-string
ENVIRONMENT=production
FRONTEND_URL=https://app.nutrinest.ai

# API
API_HOST=0.0.0.0
API_PORT=10000
```

### 2. Supabase Setup

1. Create project in Mumbai region
2. Run migrations via SQL editor
3. Configure authentication settings
4. Add redirect URLs: `https://app.nutrinest.ai/auth/callback`

### 3. Vercel Deployment

1. Link repository
2. Set environment variables
3. Deploy

### 4. Render Deployment

1. Create web service
2. Build command: `pip install -r requirements.txt`
3. Start command: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
4. Set environment variables
5. Add PostgreSQL database if not using Supabase

### 5. DNS Configuration

```
A record: @ → 76.76.217.31 (Vercel)
CNAME: www → cname.vercel-dns.com
A record: api → <Render service IP>
```

## API Endpoints (Ready for Testing)

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | /api/auth/register | User registration |
| POST | /api/auth/login | User login |
| POST | /api/auth/logout | User logout |
| GET | /api/auth/me | Current user |
| GET | /api/profile | Get profile |
| POST | /api/profile | Create profile |
| PUT | /api/profile | Update profile |
| GET | /api/health/conditions | List conditions |
| POST | /api/health/conditions | Add condition |
| GET | /api/health/allergies | List allergies |
| POST | /api/health/allergies | Add allergy |
| GET | /api/foods/search | Search foods |
| GET | /api/foods/{id} | Get food details |
| GET | /api/foods/provider-status | Provider status |
| GET | /api/meals/today | Get today's plan |
| POST | /api/meals/generate | Generate plan |
| POST | /api/meals/log-meal | Log consumed meal |
| GET | /api/exercise/recommendations | Weekly recommendations |
| POST | /api/activity/log | Log activity |
| GET | /api/activity/history | Activity history |
| POST | /api/assistant/message | Send message to assistant |
| GET | /api/assistant/conversations | List conversations |

## Testing Checklist

- [ ] Health endpoint: `GET /health`
- [ ] Auth flow: register, login, logout
- [ ] Profile CRUD operations
- [ ] Food search with USDA
- [ ] Meal plan generation
- [ ] Activity logging
- [ ] Assistant messaging
- [ ] RLS policies enforced
- [ ] Rate limiting working
- [ ] CORS configured correctly

## Rollout Plan

1. **Staging**: Deploy to staging environment
2. **Testing**: Internal testing with test accounts
3. **Beta**: Limited user beta
4. **Production**: Full release

## Monitoring

- Render logs for backend errors
- Vercel analytics for frontend
- Supabase for database performance
- Consider adding Sentry for error tracking

## Rollback Procedure

- Frontend: Vercel rollback via dashboard
- Backend: Git revert to previous commit
- Database: Migrations are additive, use Supabase restore point