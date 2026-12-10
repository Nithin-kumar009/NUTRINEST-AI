# NUTRINEST AI Architecture

## Overview

NUTRINEST AI is a modular, full-stack application designed for safety-critical health decisions. The architecture emphasizes:

- **Separation of concerns**: Frontend, backend, and database are cleanly separated
- **Provider independence**: Nutrition data can come from multiple sources
- **Clinical safety**: Safety checks and validation are built into every recommendation
- **Data privacy**: RLS, secure auth, and minimal data exposure

## High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                        NUTRINEST AI                              │
├─────────────────┬─────────────────────────────────────────────────┤
│   FRONTEND      │             BACKEND (API)                     │
│  (React/TS)     │         (Python/FastAPI)                      │
│                 │                                               │
│  ┌─────────┐    │  ┌─────────────────────────────────────────┐  │
│  │  Landing│    │  │  Auth Service  │  Profile Service       │  │
│  │  Page   │    │  │                │  (Health, Settings)    │  │
│  └─────────┘    │  └─────────────────────────────────────────┘  │
│                 │                                               │
│  ┌─────────┐    │  ┌─────────────────┬───────────────────────┐  │
│  │  Auth   │    │  │  Nutrition API  │  Recommendation API │  │
│  │  Pages  │────│──│  (Food Search) │  (Meal Plans)       │  │
│  └─────────┘    │  └─────────────────┴───────────────────────┘  │
│                 │                                               │
│  ┌─────────┐    │  ┌─────────────────────────────────────────┐  │
│  │ Dashboard│   │  │  Nutrition Providers   │  AI Services   │  │
│  │        │    │  │  (USDA, Edamam, Ind.)  │  (LLM, Safety) │  │
│  └─────────┘    │  └─────────────────────────────────────────┘  │
│                 │                                               │
└─────────────────┴─────────────────────────────────────────────────┘
                           │
                    ┌──────▼──────┐
                    │   SUPABASE  │
                    │  (PostgreSQL│
                    │  + Auth)    │
                    └─────────────┘
```

## Technology Choices

### Frontend: React + Vite + TypeScript

**Why these choices:**
- React 18: Stable, well-supported, excellent ecosystem
- Vite: Fast development HMR, optimized builds
- TypeScript: Compile-time safety for complex health data
- Tailwind CSS: Rapid UI development with design system
- React Router: SPA navigation
- TanStack Query: Server state management, caching
- React Hook Form + Zod: Type-safe form validation

### Backend: Python + FastAPI

**Why these choices:**
- FastAPI: Automatic OpenAPI docs, async support, Pydantic validation
- Python 3.11+: Modern language features, good performance
- Supabase client: Direct database access without ORM overhead
- Pydantic: Data validation and serialization
- httpx: Async HTTP client for API integrations

### Database: Supabase PostgreSQL

**Why these choices:**
- Postgres: ACID compliance, powerful querying
- Supabase: Built-in auth, real-time, RLS
- RLS: Row-level security for data isolation
- Row-level policies: Fine-grained access control

### AI Integration

**Provider-agnostic design:**
- LLM service abstracts provider differences
- Configurable via environment variables
- OpenAI or Anthropic supported out of the box
- Structured output via Pydantic validation

## Data Flow Patterns

### Authentication Flow

```
User → Frontend → Sign In Form → Supabase Auth → Session Token → API Request → Backend
                                                                     ↑
                                                                     │
                                                               Verify JWT & Extract User
```

### Meal Plan Generation Flow

```
1. User requests meal plan
   ↓
2. Backend fetches user profile
   ↓
3. Identify health conditions & restrictions
   ↓
4. Check against clinical guidelines
   ↓
5. Search nutrition data (USDA → Edamam → Indian dataset)
   ↓
6. Verify food safety (no allergens, respects restrictions)
   ↓
7. Call LLM with structured prompt
   ↓
8. Parse and validate AI response
   ↓
9. Run independent safety check
   ↓
10. Save recommendation with audit trail
   ↓
11. Return to frontend
```

### Nutrition Data Acquisition Flow

```
Food Search → Provider Priority:
  1. USDA FoodData Central (always available, free)
  2. Edamam (optional, requires credentials)
  3. Indian dataset (requires licensing)

  If primary unavailable → try secondary → try tertiary

Data Normalization:
  - Convert all nutrients to standard format
  - Track source metadata
  - Calculate per-100g values
  - Handle serving size conversions
```

## Module Descriptions

### Frontend Modules

| Module | Purpose |
|--------|---------|
| `LandingPage` | First impression, marketing, sign-up funnel |
| `Auth Pages` | Authentication flows, session management |
| `Onboarding` | Multi-step health profile collection |
| `Dashboard` | Central hub with today's recommendations |
| `Diet Planner` | Meal plan display, regeneration, food details |
| `Tracker` | Meal logging, activity logging, weight tracking |
| `Assistant` | Chat interface for nutrition questions |
| `Settings` | Profile updates, consent management, privacy |

### Backend Modules

| Module | Purpose |
|--------|---------|
| `Auth` | Token verification, user session handling |
| `Profile` | CRUD operations for user health profiles |
| `Health` | Health conditions, allergies, restrictions management |
| `Foods` | Food search, nutrition data from providers |
| `Meals` | Meal plan generation, storage, retrieval |
| `Exercise` | Activity recommendations, logging |
| `Assistant` | AI nutrition assistant chat |

### Services

| Service | Key Functions |
|---------|---------------|
| `NutritionService` | Provider orchestration, data normalization |
| `LLMService` | Provider-agnostic AI calls |
| `RecommendationService` | Meal plan generation with safety checks |
| `ExerciseService` | Activity recommendations based on profile |
| `AssistantService` | Chat handling with safety constraints |

## Security Architecture

### Defense in Depth

1. **Network Layer**
   - CORS configuration (frontend allowed origins only)
   - Rate limiting on sensitive endpoints
   - HTTPS enforced in production

2. **Authentication Layer**
   - Supabase Auth with JWT
   - Session management via HttpOnly cookies
   - Token refresh mechanism

3. **Authorization Layer**
   - Row Level Security (RLS) on all tables
   - Policy functions verify user ownership
   - Service role key never exposed to frontend

4. **Data Protection Layer**
   - Input validation via Pydantic
   - No sensitive data in logs
   - Audit trail for recommendations
   - Consent tracking for health data

5. **Application Layer**
   - Safety checks before any recommendation
   - Clinical guideline enforcement
   - Allergy/restriction validation

## Clinical Safety

### Validation Layers

1. **Input Validation**
   - Profile completeness check
   - Health condition verification
   - Allergy cross-reference

2. **Guideline Compliance**
   - Clinical guidelines database
   - Condition-specific restrictions
   - Age-appropriate recommendations

3. **AI Output Validation**
   - JSON schema validation
   - Nutrient value reasonableness
   - Safety warning generation

4. **Independent Safety Check**
   - Re-verification of allergies
   - Condition contraindications
   - Risk factor assessment

### Escalation Protocol

| Risk Level | Action |
|------------|--------|
| Low | Standard recommendations |
| Moderate | Warning + disclaimer |
| High | Escalate to professional review message |

## Data Sources & Attribution

### Primary: USDA FoodData Central
- Public domain data
- Comprehensive nutrient database
- API key required (free registration)

### Secondary: Edamam Food Database
- Requires subscription
- High-quality food data
- API key required

### Tertiary: Indian Food Composition
- Requires licensing from ICMR-NIN IFCT
- Import-ready architecture
- Must be properly licensed

## Deployment Architecture

```
┌─────────────────┐
│   Vercel      │
│  (Frontend)    │
└────────┬────────┘
         │ HTTPS
         ▼
┌─────────────────┐
│   Render       │
│  (Backend API) │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│   Supabase     │
│  (Database +   │
│   Auth)        │
└─────────────────┘
```

### Environment Variables

**Frontend (.env):**
- `VITE_SUPABASE_URL` - Supabase project URL
- `VITE_SUPABASE_ANON_KEY` - Public anon key
- `VITE_API_BASE_URL` - Backend API URL

**Backend (.env):**
- `SUPABASE_URL`, `SUPABASE_ANON_KEY`, `SUPABASE_SERVICE_ROLE_KEY`
- `USDA_API_KEY` - USDA FoodData Central API key
- `EDAMAM_APP_ID`, `EDAMAM_APP_KEY` - Edamam credentials (optional)
- `AI_PROVIDER`, `AI_API_KEY`, `AI_MODEL` - LLM configuration
- `SECRET_KEY` - JWT signing key
- `FRONTEND_URL` - Allowed CORS origin
- `ENVIRONMENT` - development/production

## Monitoring & Logging

- Structured logging with structlog
- Request/response logging for debugging
- Async log writing to avoid blocking
- No sensitive data in logs
- Error tracking with user context (sanitized)

## Scalability Considerations

- Stateless API (scales horizontally)
- Connection pooling for database
- Caching for nutrition data
- CDN for static assets
- Read replicas for heavy read traffic