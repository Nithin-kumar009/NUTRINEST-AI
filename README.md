# NUTRINEST AI

AI-powered personalized nutrition and fitness platform.

## Overview

NUTRINEST AI helps users understand and manage their nutrition and physical activity through personalized food recommendations and exercise guidance based on their personal profile, diagnosed health conditions, dietary preferences, and lifestyle.

## Tech Stack

- **Frontend:** React 18, Vite, TypeScript, Tailwind CSS, shadcn/ui, React Router, TanStack Query, React Hook Form, Zod, Recharts, Lucide React
- **Backend:** Python 3.11+, FastAPI, Pydantic, SQLAlchemy/Supabase client
- **Database & Auth:** Supabase PostgreSQL, Supabase Auth, Row Level Security
- **AI:** Configurable LLM provider via backend environment variables
- **Deployment:** Frontend → Vercel, Backend → Render, DB/Auth → Supabase

## Project Structure

```
nutrinest-ai/
├── client/                    # React frontend
│   ├── src/
│   │   ├── components/        # Reusable UI components
│   │   ├── pages/             # Page components
│   │   ├── layouts/           # Layout components
│   │   ├── hooks/             # Custom React hooks
│   │   ├── services/          # API services & client utilities
│   │   ├── api/               # API client & types
│   │   ├── context/           # React context providers
│   │   ├── types/             # TypeScript types
│   │   ├── utils/             # Utility functions
│   │   ├── assets/            # Static assets
│   │   └── styles/            # Global styles
│   ├── package.json
│   ├── tsconfig.json
│   ├── vite.config.ts
│   └── tailwind.config.ts
├── server/                    # FastAPI backend
│   ├── app/
│   │   ├── api/               # API routes
│   │   ├── core/              # Core configuration
│   │   ├── models/            # Database models
│   │   ├── schemas/           # Pydantic schemas
│   │   ├── services/          # Business logic services
│   │   │   ├── nutrition/     # Nutrition-specific services
│   │   │   │   ├── providers/     # Provider adapters
│   │   │   │   └── normalization/ # Nutrient normalization
│   │   │   ├── ai/            # AI services
│   │   │   ├── exercise/      # Exercise services
│   │   │   └── safety/        # Safety validation
│   │   ├── repositories/      # Data access layer
│   │   └── utils/             # Utility functions
│   ├── requirements.txt
│   └── .env.example
├── supabase/                  # Supabase configuration
│   ├── migrations/            # SQL migration files
│   └── seed/                  # Seed data
├── docs/                      # Documentation
│   ├── architecture.md
│   ├── database.md
│   ├── api.md
│   ├── deployment.md
│   ├── security.md
│   └── nutrition-data-sources.md
├── CLAUDE.md                  # Development rules
├── README.md                  # This file
└── .gitignore
```

## Getting Started

### Prerequisites

- Node.js 18+ and npm
- Python 3.11+
- Supabase account
- USDA FoodData Central API key (free)
- Optional: Edamam Food Database API credentials
- Optional: AI provider API key (OpenAI, Anthropic, etc.)

### Environment Variables

Create `.env` files from examples:

**Backend (`server/.env`):**
```bash
cp server/.env.example server/.env
# Edit with your values
```

**Frontend (`client/.env`):**
```bash
cp client/.env.example client/.env
# Edit with your values
```

### Backend Setup

```bash
cd server
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
# Run migrations (see Database section)
uvicorn app.main:app --reload
```

### Frontend Setup

```bash
cd client
npm install
npm run dev
```

### Database Migrations

```bash
# Apply migrations to Supabase
# Using Supabase CLI or dashboard SQL editor
# Files in supabase/migrations/ in order
```

## Development

### Running Tests

```bash
# Backend tests
cd server && pytest

# Frontend tests
cd client && npm test
```

### Building

```bash
# Frontend build
cd client && npm run build

# Backend validation
cd server && python -m py_compile app/main.py
```

## API Documentation

When running locally, API docs available at:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## Deployment

See `docs/deployment.md` for detailed deployment instructions.

- Frontend: Vercel
- Backend: Render
- Database: Supabase

## Documentation

- `docs/architecture.md` — System architecture
- `docs/database.md` — Database schema & migrations
- `docs/api.md` — API reference
- `docs/deployment.md` — Deployment guide
- `docs/security.md` — Security & privacy
- `docs/nutrition-data-sources.md` — Nutrition data providers

## License

Proprietary — NUTRINEST AI