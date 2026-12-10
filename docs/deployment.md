# NUTRINEST AI Deployment Guide

## Architecture Overview

```
┌─────────────────┐
│   Vercel      │
│  (Frontend)    │
│  CDN + Edge    │
└────────┬────────┘
         │ HTTPS (port 443)
         ▼
┌─────────────────┐
│   Render       │
│  (Backend API) │
│  Python/uvicorn│
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│   Supabase     │
│  (PostgreSQL + │
│   Auth)        │
└─────────────────┘
```

## Prerequisites

### Domains
- Primary: nutrinest.ai
- API: api.nutrinest.ai
- Frontend: app.nutrinest.ai (optional)

### Services Required
1. **GitHub** - Source code repository
2. **Supabase** - Database and authentication
3. **Vercel** - Frontend hosting
4. **Render** - Backend API hosting
5. **USDA API** - Nutrition data (optional)
6. **Edamam** - Secondary nutrition data (optional)
7. **AI Provider** - OpenAI or Anthropic

## Step 1: Supabase Setup

### Create Project
1. Go to [supabase.com](https://supabase.com)
2. Create new project
3. Select "India (Mumbai)" region for data residency
4. Note: `SUPABASE_URL`, `SUPABASE_ANON_KEY`, `SUPABASE_SERVICE_ROLE_KEY`

### Configure Authentication
1. Enable "External" email provider in Auth settings
2. Configure URL settings:
   - Site URL: `https://app.nutrinest.ai`
   - Redirect URLs: `https://app.nutrinest.ai/auth/callback`
3. Set JWT expiration to 60 minutes

### Run Migrations
Apply migrations via Supabase dashboard SQL editor:

```sql
-- Run files in order:
supabase/migrations/20240101000000_initial_schema.sql
supabase/migrations/20240101000001_rls_policies.sql
```

### Enable RLS
All RLS policies are included in the migration file. Verify:
```sql
SELECT tablename, rowsecurity FROM pg_tables WHERE schemaname = 'public';
```

## Step 2: Backend (Render) Setup

### Create Render Service
1. Go to [render.com](https://render.com)
2. Create "Web Service"
3. Connect to GitHub repository
4. Build command: `pip install -r requirements.txt`
5. Start command: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`

### Environment Variables
Set in Render dashboard:

```
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_ANON_KEY=your-anon-key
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

### Build Settings
- **Build Command:** `pip install -r requirements.txt`
- **Start Command:** `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
- **Python Version:** 3.11
- **Auto Deploy:** Yes (from main branch)

### Custom Domain
1. Add custom domain: `api.nutrinest.ai`
2. Render provides SSL certificate automatically

## Step 3: Frontend (Vercel) Setup

### Import Project
1. Go to [vercel.com](https://vercel.com)
2. Import GitHub repository
3. Select `/client` directory as root

### Environment Variables
In Vercel dashboard, set:

```
VITE_SUPABASE_URL=https://your-project.supabase.co
VITE_SUPABASE_ANON_KEY=your-anon-key
VITE_API_BASE_URL=https://api.nutrinest.ai
```

### Build Settings
- **Framework Preset:** Vite
- **Root Directory:** `/client`
- **Build Command:** `npm run build`
- **Output Directory:** `dist`

### Custom Domain
1. Add domain: `app.nutrinest.ai`
2. Vercel provides DNS records to add
3. SSL certificate auto-provisioned

## Step 4: DNS Configuration

### Recommended DNS Settings

```
# At your domain registrar (e.g., GoDaddy, Cloudflare)

# A records for apex domain
@    A    76.76.217.31    # Vercel edge

# CNAME for www
www    CNAME    cname.vercel-dns.com

# A record for API subdomain
api    A    <Render service IP>    # Get from Render dashboard

# Optional: CNAME for API as alternative
api    CNAME    <Render custom domain if using>
```

### Cloudflare Specific
If using Cloudflare:
1. Set orange cloud (proxied) for DDoS protection
2. Enable "Always Use HTTPS"
3. Enable "Auto Minify" for CSS/JS/HTML
4. Configure page rules for caching

## Step 5: CORS Configuration

### Backend CORS
Configured in `app/main.py`:
```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "https://app.nutrinest.ai",
        "https://www.nutrinest.ai",
        "http://localhost:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

### Update for Production
Add production URLs to `ALLOWED_ORIGINS` in config.

## Step 6: Secrets Management

### Never Commit
- `.env` files
- `.env.*` patterns
- Service role keys
- API keys
- Secret keys

### Required Secrets

**Frontend:**
```
VITE_SUPABASE_URL - Public Supabase URL
VITE_SUPABASE_ANON_KEY - Public anon key
VITE_API_BASE_URL - Backend API URL
```

**Backend:**
```
SUPABASE_URL - Database URL
SUPABASE_ANON_KEY - Public key
SUPABASE_SERVICE_ROLE_KEY - Admin key (NEVER frontend)
USDA_API_KEY - Nutrition API
EDAMAM_APP_ID/KEY - Optional nutrition API
AI_API_KEY - LLM provider
SECRET_KEY - JWT signing key
```

### Generate Strong Secrets
```bash
# Generate SECRET_KEY
python -c "import secrets; print(secrets.token_urlsafe(32))"

# Generate random string
openssl rand -base64 32
```

## Step 7: Database Migrations (Production)

### Option 1: Via Supabase CLI (Recommended)

```bash
# Install Supabase CLI
curl -L https://github.com/supabase/cli/releases/latest/download/supabase_linux_amd64.tar.gz | tar xz
sudo mv supabase /usr/local/bin

# Link to project
supabase link --project-ref your-project-ref

# Push migrations
supabase db push
```

### Option 2: Via SQL Editor

1. Open Supabase dashboard
2. Navigate to SQL editor
3. Run migrations in order from `supabase/migrations/`

## Step 8: Monitoring & Logging

### Render Logs
- View via Render dashboard
- Set up log drain for external storage
- Configure alerts for error spikes

### Health Checks
Health endpoint accessible at: `https://api.nutrinest.ai/health`

```json
{
  "status": "healthy",
  "environment": "production"
}
```

### External Monitoring
Consider:
- **UptimeRobot** - HTTP health checks
- **Logtail** - Log aggregation
- **Sentry** - Error tracking

## Step 9: Testing Deployment

### Smoke Tests

1. **Health Check**
   ```bash
   curl https://api.nutrinest.ai/health
   ```

2. **Auth Flow**
   - Register new account
   - Login
   - Verify JWT token

3. **Profile Creation**
   - Create profile
   - Get profile
   - Update profile

4. **Meal Plan Generation**
   - Without AI API key (should use fallback)
   - With AI API key (should generate)

5. **Food Search**
   - Search for "rice"
   - Verify USDA data returned

### Verify RLS

Test that users cannot access others' data:
```bash
# Try to access another user's profile
curl -H "Authorization: Bearer invalid-token" https://api.nutrinest.ai/api/profile
# Expected: 401 Unauthorized
```

## Step 10: Post-Deployment

### Update OAuth Redirect URLs
If using Google/Facebook auth:
- Add: `https://app.nutrinest.ai/auth/callback`

### Verify Email Templates
Test:
- Password reset emails
- Email verification

### Analytics Setup
- Configure domain in Google Analytics
- Add tracking code to index.html

### CDN Purge
If you see cached 404s after deployment:
```bash
# Vercel
vercel --token your-token --prod

# Or use dashboard
```

## Configuration Files

### Render.yaml (Optional)
```yaml
services:
  - type: web
    name: nutrinest-api
    env: python
    buildCommand: pip install -r requirements.txt
    startCommand: uvicorn app.main:app --host 0.0.0.0 --port $PORT
    envVars:
      - key: SUPABASE_URL
        fromSecret: SUPABASE_URL
      - key: SUPABASE_ANON_KEY
        fromSecret: SUPABASE_ANON_KEY
      - key: SUPABASE_SERVICE_ROLE_KEY
        fromSecret: SUPABASE_SERVICE_ROLE_KEY
```

### vercel.json
```json
{
  "version": 2,
  "builds": [
    {
      "src": "client/package.json",
      "use": "@vercel/static-build",
      "config": {
        "distDir": "dist",
        "outputDirectory": "dist"
      }
    }
  ],
  "routes": [
    {
      "src": "/api/(.*)",
      "dest": "https://api.nutrinest.ai/api/$1"
    },
    {
      "src": "/(.*)",
      "dest": "/$1"
    }
  ]
}
```

## Troubleshooting

### Common Issues

**CORS Errors**
- Check `FRONTEND_URL` matches actual domain
- Verify origin in `allow_origins` list
- Clear browser cache

**Database Connection**
- Verify `SUPABASE_URL` is correct
- Check firewall rules
- Confirm RLS policies enabled

**API Returns 500**
- Check Render logs for Python errors
- Verify all required env vars set
- Test database connectivity

**Authentication Fails**
- Verify email provider settings in Supabase
- Check redirect URLs in Auth settings
- Test with known good credentials

### Rollback Procedure

1. **Frontend**
   - Revert to previous deployment in Vercel dashboard
   - Or: `vercel --prod --rollback`

2. **Backend**
   - Create new deploy without the changes
   - Or: Use Render's manual rollback

3. **Database**
   - Migrations are additive by design
   - Rollback scripts stored in `supabase/migrations/`

## Scaling Considerations

### Horizontal Scaling
- Render handles scaling automatically
- Database connections pooled via Supabase

### Rate Limiting
- Implement API key rotation for providers
- Add Redis for distributed rate limiting

### Caching
- Redis for food data caching
- SWR/TanStack Query for frontend caching

### CDN
- Vercel provides global CDN
- Static assets cached automatically

## Security Checklist

Pre-deployment:
- [ ] All secrets in environment variables
- [ ] Service role key never in frontend code
- [ ] CORS origins restricted
- [ ] RLS policies applied
- [ ] Rate limiting configured
- [ ] HTTPS enforced
- [ ] Security headers configured

Post-deployment:
- [ ] Health check endpoint working
- [ ] No sensitive data in logs
- [ ] Error messages sanitized
- [ ] Monitoring configured
- [ ] Backups enabled (Supabase automatic)