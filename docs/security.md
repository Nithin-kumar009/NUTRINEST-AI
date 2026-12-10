# NUTRINEST AI Security & Privacy Documentation

## Security Philosophy

NUTRINEST AI handles sensitive health data and follows a security-first approach. Security is implemented as a core feature, not an afterthought.

## Threat Model

### Assets
- User health data (profiles, conditions, allergies)
- Nutrition recommendations
- Physical activity logs
- Weight measurements
- Chat conversation history

### Threat Actors
- External attackers seeking to steal health data
- Malicious insiders with partial access
- Attackers attempting to manipulate recommendations
- Users attempting to access others' data

### Attack Vectors
- Authentication bypass
- Authorization escalation
- Injection attacks
- Data exfiltration
- Session hijacking

## Implemented Controls

### Authentication

**Supabase Auth**
- Email/password authentication
- JWT token-based sessions
- Automatic token refresh
- Email verification required

**Token Security**
- HTTPS-only cookies
- Short-lived access tokens (30 minutes)
- Refresh token rotation
- Secure token storage on frontend

### Authorization

**Row Level Security (RLS)**
All database tables have RLS enabled with policies ensuring users can only access their own data.

Example policy for meal plans:
```sql
CREATE POLICY "Users can view own meal plans"
    ON meal_plans
    FOR SELECT
    USING (auth.uid() = user_id);
```

**Backend Authorization**
- All API endpoints verify JWT tokens
- User ID extracted from token, never from request body
- Consistent authorization checks across all operations

### Data Protection

**Encryption**
- TLS 1.3 for all network traffic
- At-rest encryption via Supabase
- Passwords hashed with Argon2

**Sensitive Data Handling**
- Service role key never exposed to frontend
- No sensitive data in logs
- Error messages don't reveal system internals
- Health conditions stored as text, not classified medical data

### Input Validation

**Pydantic Models**
All API inputs validated with Pydantic:
```python
class ProfileUpdate(BaseModel):
    weight_kg: Optional[float] = Field(None, gt=0, le=500)
    activity_level: Optional[ActivityLevel] = None
```

**Sanitization**
- SQL injection prevented via parameterized queries
- XSS prevented via React's auto-escaping
- File uploads: not permitted

### API Security

**CORS**
Strict CORS policy allowing only configured frontend origins:
```python
ALLOWED_ORIGINS = [
    "https://nutrinest.ai",
    "https://www.nutrinest.ai",
    "http://localhost:5173",  # Development
]
```

**Rate Limiting**
Rate limiting applied to sensitive endpoints:
- Login: 5 requests per 5 minutes
- Food search: 100 requests per 15 minutes
- Meal generation: 10 requests per hour

**Request Signing**
Not currently implemented (planned for production)

## Privacy Controls

### Data Minimization
Only collect data essential for providing service:
- Profile: age, gender, height, weight (for calculations)
- Health: conditions, allergies (for safety)
- Dietary preferences: for meal planning
- Activity logs: for progress tracking

### User Rights

**Data Access**
Users can view all their data via API endpoints.

**Data Correction**
Users can update their profile and health information.

**Data Deletion**
Account deletion triggers cascade delete of all related data.

**Data Portability**
Future: Export functionality for health data.

### Consent Management

**Consent Tracking Table**
```sql
user_consents (
    user_id UUID,
    consent_type VARCHAR(100),
    granted BOOLEAN,
    granted_at TIMESTAMP,
    updated_at TIMESTAMP
)
```

**Required Consents**
- Health data processing consent
- AI recommendation consent
- Data storage consent

### Indian Data Protection (DPDP Act 2023)

NUTRINEST AI aligns with Indian data protection requirements:

1. **Lawful Basis for Processing**
   - User consent for health data
   - Contractual necessity for service provision
   - Legitimate interest for safety checks

2. **Data Fidelity**
   - Accuracy checks and user correction mechanisms
   - Regular data validation

3. **Purpose Limitation**
   - Data used only for nutrition recommendations
   - No secondary use without explicit consent

4. **Data Protection Officer**
   - Contact: privacy@nutrinest.ai
   - Respond to inquiries within 7 days

5. **Data Localization**
   - All data stored in India (Supabase Mumbai region)
   - No cross-border transfer without adequate safeguards

## Clinical Safety

### Recommendation Safety Pipeline

1. **Input Validation**
   - Profile completeness check
   - Health data validation
   - Allergy verification

2. **Guideline Compliance**
   - Condition-specific restrictions
   - Age-appropriate recommendations
   - Medical guideline adherence

3. **AI Output Validation**
   - Structured JSON schema validation
   - Nutrient value reasonableness checks
   - Safety warning generation

4. **Independent Safety Check**
   - Re-verification of allergies
   - Condition contraindications
   - Risk factor assessment

### Escalation Protocol

| Risk Level | Action |
|------------|--------|
| Low | Standard recommendations with disclaimer |
| Moderate | Warning about limitations |
| High | Message: "Professional guidance needed" |

### Clinical Data Disclaimer
All recommendations are educational, not medical advice.

## Audit Logging

### What's Logged
- Authentication events (login, logout, failed attempts)
- Profile updates
- Meal plan generation
- Safety check results
- Data access patterns

### What's NOT Logged
- Raw health condition details
- Specific meal content
- Chat conversations (only for debugging with user consent)

### Access Controls
Audit logs are readable by system administrators only.

## Incident Response

### Security Incident Process

1. **Detection**
   - Monitor auth events
   - Review access logs
   - User reports

2. **Assessment**
   - Classify impact (low/medium/high)
   - Determine affected data
   - Estimate exposure window

3. **Response**
   - Containment (block compromised tokens)
   - Investigation (root cause analysis)
   - Remediation (fixes, security patches)

4. **Communication**
   - Affected users notified within 72 hours
   - Regulatory reporting if required

5. **Post-Incident**
   - Lessons learned documented
   - Security improvements implemented

### Contact
- Security Team: security@nutrinest.ai
- 24/7 Incident Response: emergency security@nutrinest.ai

## Compliance

### Standards Adhered To
- OWASP Top 10 mitigations
- ISO 27001 security controls (planned certification)
- HIPAA principles (not a covered entity)
- Indian DPDP Act 2023

### Regular Security Reviews
- Quarterly penetration testing
- Annual security audit
- Monthly dependency scans
- Continuous vulnerability monitoring

## Security Architecture Summary

| Layer | Controls |
|-------|----------|
| Network | TLS 1.3, CORS, Rate limiting |
| API | JWT auth, input validation, error handling |
| Database | RLS policies, parameterized queries, encryption |
| Application | Type safety, validation, sanitization |
| Data | Minimization, retention limits, secure deletion |

## Getting Help

**Security Questions:** security@nutrinest.ai
**Bug Reports:** security@nutrinest.ai (PGP key available)
**Privacy Requests:** privacy@nutrinest.ai