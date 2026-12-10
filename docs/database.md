# NUTRINEST AI Database Documentation

## Overview

NUTRINEST AI uses PostgreSQL via Supabase with comprehensive Row Level Security (RLS) policies. This document describes the database schema, relationships, and migration process.

## Database Structure

### Tables Overview

| Table | Purpose | Relationships |
|-------|---------|---------------|
| `profiles` | User health profiles | `auth.users` (1:1) |
| `health_conditions` | Condition catalog | N/A (reference) |
| `user_health_conditions` | User's conditions | `profiles`, `health_conditions` |
| `allergies` | User allergies | `profiles` (1:N) |
| `dietary_preferences` | User's preferences | `profiles` (1:N) |
| `food_intolerances` | User's intolerances | `profiles` (1:N) |
| `medical_restrictions` | User's restrictions | `profiles` (1:N) |
| `food_items` | Cached nutrition data | N/A |
| `food_nutrients` | Nutrient details | `food_items` (1:N) |
| `food_source_records` | Data provenance | N/A |
| `recipes` | Recipe definitions | N/A |
| `recipe_ingredients` | Recipe components | `recipes`, `food_items` |
| `meal_plans` | Generated meal plans | `profiles` (1:N) |
| `meal_plan_items` | Plan components | `meal_plans`, `food_items` |
| `meal_logs` | Consumed meals | `profiles` (1:N) |
| `activity_logs` | Exercise logs | `profiles` (1:N) |
| `weight_logs` | Weight measurements | `profiles` (1:N) |
| `chat_conversations` | Assistant chats | `profiles` (1:N) |
| `chat_messages` | Conversation messages | `chat_conversations` (1:N) |
| `recommendation_audits` | Safety audit trail | `profiles` (1:N) |
| `user_consents` | Consent tracking | `profiles` (1:1) |

## Detailed Schema

### Core Tables

#### profiles
Stores user health profile information required for personalized recommendations.

```sql
profiles (
    user_id UUID PRIMARY KEY REFERENCES auth.users(id),
    full_name VARCHAR(100) NOT NULL,
    gender VARCHAR(20),
    date_of_birth TIMESTAMP,
    height_cm DECIMAL(5,2) CHECK (height_cm > 0 AND height_cm <= 300),
    weight_kg DECIMAL(6,2) CHECK (weight_kg > 0 AND weight_kg <= 500),
    activity_level VARCHAR(50) NOT NULL DEFAULT 'sedentary',
    dietary_preference VARCHAR(50) NOT NULL DEFAULT 'omnivore',
    meal_frequency VARCHAR(20) NOT NULL DEFAULT 'three',
    nutrition_goals TEXT,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
)
```

#### user_health_conditions
Links users to their diagnosed health conditions.

```sql
user_health_conditions (
    id UUID PRIMARY KEY,
    user_id UUID NOT NULL REFERENCES auth.users(id) ON DELETE CASCADE,
    condition_id UUID REFERENCES health_conditions(id),
    condition_name VARCHAR(200) NOT NULL,
    diagnosis_date DATE,
    notes TEXT,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
)
```

#### allergies
Records user's food allergies for safety checks.

```sql
allergies (
    id UUID PRIMARY KEY,
    user_id UUID NOT NULL REFERENCES auth.users(id) ON DELETE CASCADE,
    allergen_name VARCHAR(200) NOT NULL,
    allergen_type VARCHAR(100),
    severity VARCHAR(50) DEFAULT 'mild' CHECK (severity IN ('mild', 'moderate', 'severe')),
    reaction_notes TEXT,
    confirmed BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
)
```

### Health Condition Categories

The `health_conditions` table contains common condition categories:

- Diabetes (Type 1, Type 2, gestational)
- Chronic Kidney Disease
- Cardiovascular Disease
- Hypertension
- Liver Disease
- Pregnancy
- Food Allergies
- Intolerances

### Nutrition Data Tables

#### food_items
Cached nutrition data from external providers with full attribution.

```sql
food_items (
    id UUID PRIMARY KEY,
    name VARCHAR(300) NOT NULL,
    description TEXT,
    brand VARCHAR(200),
    category VARCHAR(100),
    is_common_food BOOLEAN DEFAULT TRUE,
    source VARCHAR(50) NOT NULL CHECK (source IN ('usda', 'edamam', 'indian_dataset', 'user_generated')),
    provider_id VARCHAR(200),
    data_retrieved_date TIMESTAMP,
    license_info VARCHAR(500),
    created_at TIMESTAMP DEFAULT NOW()
)
```

#### food_nutrients
Individual nutrient values for each food item.

```sql
food_nutrients (
    id UUID PRIMARY KEY,
    food_item_id UUID NOT NULL REFERENCES food_items(id) ON DELETE CASCADE,
    nutrient_name VARCHAR(100) NOT NULL,
    amount DECIMAL(12,4),
    unit VARCHAR(50),
    is_estimated BOOLEAN DEFAULT FALSE,
    source VARCHAR(50),
    provider_nutrient_id VARCHAR(200),
    created_at TIMESTAMP DEFAULT NOW()
)
```

Common nutrients tracked:
- Energy (calories)
- Protein
- Carbohydrates
- Total fat
- Saturated fat
- Trans fat
- Cholesterol
- Sodium
- Potassium
- Fiber
- Sugars
- Calcium
- Iron
- Vitamin A
- Vitamin C
- Vitamin D
- Omega-3 fatty acids

### Meal Planning Tables

#### meal_plans
AI-generated personalized meal plans.

```sql
meal_plans (
    id UUID PRIMARY KEY,
    user_id UUID NOT NULL REFERENCES auth.users(id) ON DELETE CASCADE,
    plan_date DATE NOT NULL,
    status VARCHAR(50) DEFAULT 'draft' CHECK (status IN ('draft', 'generated', 'accepted', 'regenerated')),
    notes TEXT,
    total_calories DECIMAL(10,2),
    total_protein_g DECIMAL(10,2),
    total_carbs_g DECIMAL(10,2),
    total_fat_g DECIMAL(10,2),
    generated_by_ai VARCHAR(50),
    confidence_score DECIMAL(4,2) CHECK (confidence_score >= 0 AND confidence_score <= 1),
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
)
```

#### meal_plan_items
Individual meals within a plan.

```sql
meal_plan_items (
    id UUID PRIMARY KEY,
    meal_plan_id UUID NOT NULL REFERENCES meal_plans(id) ON DELETE CASCADE,
    meal_type VARCHAR(50) NOT NULL CHECK (meal_type IN ('breakfast', 'mid_morning_snack', 'lunch', 'evening_snack', 'dinner')),
    food_item_id UUID REFERENCES food_items(id),
    food_name VARCHAR(300) NOT NULL,
    portion_grams DECIMAL(8,2),
    calories DECIMAL(10,2),
    protein_g DECIMAL(10,2),
    carbs_g DECIMAL(10,2),
    fat_g DECIMAL(10,2),
    preparation_instructions TEXT,
    safety_warning TEXT,
    is_alternative BOOLEAN DEFAULT FALSE,
    order_index INTEGER,
    created_at TIMESTAMP DEFAULT NOW()
)
```

### Activity Tracking Tables

#### activity_logs
User's physical activity records.

```sql
activity_logs (
    id UUID PRIMARY KEY,
    user_id UUID NOT NULL REFERENCES auth.users(id) ON DELETE CASCADE,
    activity_type VARCHAR(50) NOT NULL,
    duration_minutes INTEGER NOT NULL,
    intensity VARCHAR(50) DEFAULT 'moderate',
    distance_km DECIMAL(8,2),
    calories_burned DECIMAL(10,2),
    notes TEXT,
    activity_date DATE NOT NULL,
    created_at TIMESTAMP DEFAULT NOW()
)
```

#### weight_logs
User's weight measurements.

```sql
weight_logs (
    id UUID PRIMARY KEY,
    user_id UUID NOT NULL REFERENCES auth.users(id) ON DELETE CASCADE,
    weight_kg DECIMAL(6,2) NOT NULL,
    logged_at TIMESTAMP DEFAULT NOW(),
    notes TEXT,
    UNIQUE(user_id, logged_at)
)
```

### Chat Tables

#### chat_conversations
AI nutrition assistant conversations.

```sql
chat_conversations (
    id UUID PRIMARY KEY,
    user_id UUID NOT NULL REFERENCES auth.users(id) ON DELETE CASCADE,
    title VARCHAR(200),
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
)
```

#### chat_messages
Individual messages in a conversation.

```sql
chat_messages (
    id UUID PRIMARY KEY,
    conversation_id UUID NOT NULL REFERENCES chat_conversations(id) ON DELETE CASCADE,
    role VARCHAR(20) NOT NULL CHECK (role IN ('user', 'assistant', 'system')),
    content TEXT NOT NULL,
    tokens_used INTEGER,
    created_at TIMESTAMP DEFAULT NOW()
)
```

## Row Level Security Policies

All tables have RLS enabled with policies ensuring users can only access their own data. Key patterns:

### Read Policies
```sql
CREATE POLICY "Users can view own meal plans"
    ON meal_plans
    FOR SELECT
    USING (auth.uid() = user_id);
```

### Write Policies
```sql
CREATE POLICY "Users can create meal plans"
    ON meal_plans
    FOR INSERT
    WITH CHECK (auth.uid() = user_id);
```

### Reference Data
Some tables (like `health_conditions`, `food_items`) are readable by all users:
```sql
CREATE POLICY "Health conditions catalog is readable"
    ON health_conditions
    FOR SELECT
    USING (true);
```

## Indexes

Essential indexes for query performance:

```sql
-- Profile lookups
CREATE INDEX idx_profiles_user_id ON profiles(user_id);

-- User health conditions
CREATE INDEX idx_user_health_conditions_user_id ON user_health_conditions(user_id);

-- Allergies
CREATE INDEX idx_allergies_user_id ON allergies(user_id);

-- Meal plans
CREATE INDEX idx_meal_plans_user_id ON meal_plans(user_id);
CREATE INDEX idx_meal_plans_date ON meal_plans(plan_date);
CREATE INDEX idx_meal_plan_items_meal_plan_id ON meal_plan_items(meal_plan_id);

-- Activity logs
CREATE INDEX idx_activity_logs_user_id ON activity_logs(user_id);
CREATE INDEX idx_activity_logs_date ON activity_logs(activity_date);

-- Weight logs
CREATE INDEX idx_weight_logs_user_id ON weight_logs(user_id);

-- Food search
CREATE INDEX idx_food_items_name ON food_items(name);
CREATE INDEX idx_food_items_source ON food_items(source);
```

## Migration Process

### Via Supabase CLI

1. Install Supabase CLI:
```bash
curl -L https://github.com/supabase/cli/releases/download/v2.0.0/supabase_2.0.0_x86_64-unknown-linux-gnu.tar.gz | tar xz
sudo mv supabase /usr/local/bin
```

2. Create migration:
```bash
supabase db push  # For local development
supabase db reset # Reset local database
```

3. Migrate to production:
```bash
supabase db dump --schema-only --file supabase/migrations/schema.sql
```

### Via SQL Editor (Recommended for this project)

1. Open Supabase dashboard
2. Navigate to SQL editor
3. Run migrations in order:
   - `20240101000000_initial_schema.sql`
   - `20240101000001_rls_policies.sql`

### Verification

After running migrations:

```sql
-- Check tables exist
SELECT tablename FROM pg_tables WHERE tablename LIKE 'user_%' ORDER BY tablename;

-- Verify RLS is enabled
SELECT tablename, rowsecurity FROM pg_tables WHERE tablename = 'meal_plans';

-- Check policies
SELECT polname, polrelid::regclass FROM pg_policies WHERE tablename = 'meal_plans';
```

## Seeding Initial Data

For development, seed with:

```sql
-- Sample health conditions
INSERT INTO health_conditions (name, category, clinical_guideline_ref) VALUES
('Diabetes', 'endocrine', 'ACAA Nutrition Guide v2.1'),
('Chronic Kidney Disease', 'renal', 'NKF KDOQI 2023'),
('Cardiovascular Disease', 'cardiac', 'ACC/AHA Guidelines 2023');

-- Sample food items
INSERT INTO food_items (name, description, source, provider_id, category) VALUES
('Brown Rice', 'Long grain brown rice', 'usda', '173944', 'grains'),
('Chicken Breast', 'Skinless chicken breast', 'usda', '17049', 'proteins'),
('Broccoli', 'Fresh broccoli Florets', 'usda', '1103194', 'vegetables');
```

## Data Integrity

### Constraints

- All UUIDs are valid (generated via `gen_random_uuid()`)
- Numeric values have sensible bounds (`height_cm`, `weight_kg`)
- Enum values are validated via CHECK constraints
- Foreign keys cascade delete appropriately

### Audit Trail

The `recommendation_audits` table tracks:
- When recommendations were generated
- Safety check results
- AI provider used
- Confidence scores

### Data Retention

- User data: Retained as long as account exists
- Chat messages: Retained for conversation history
- Activity logs: Retained indefinitely
- Weight logs: Retained indefinitely

Users can request data deletion via account deletion, which triggers:
1. Supabase auth user deletion
2. Cascade delete of all related data
3. Anonymization of chat messages (optional)