-- Initial database schema for NUTRINEST AI
-- Run these migrations in Supabase SQL editor or via migration scripts

-- Enable RLS on all tables
ALTER TABLE profiles ENABLE ROW LEVEL SECURITY;
ALTER TABLE health_conditions ENABLE ROW LEVEL SECURITY;
ALTER TABLE user_health_conditions ENABLE ROW LEVEL SECURITY;
ALTER TABLE allergies ENABLE ROW LEVEL SECURITY;
ALTER TABLE dietary_preferences ENABLE ROW LEVEL SECURITY;
ALTER TABLE food_intolerances ENABLE ROW LEVEL SECURITY;
ALTER TABLE medical_restrictions ENABLE ROW LEVEL SECURITY;
ALTER TABLE food_items ENABLE ROW LEVEL SECURITY;
ALTER TABLE food_nutrients ENABLE ROW LEVEL SECURITY;
ALTER TABLE food_source_records ENABLE ROW LEVEL SECURITY;
ALTER TABLE recipes ENABLE ROW LEVEL SECURITY;
ALTER TABLE recipe_ingredients ENABLE ROW LEVEL SECURITY;
ALTER TABLE meal_plans ENABLE ROW LEVEL SECURITY;
ALTER TABLE meal_plan_items ENABLE ROW LEVEL SECURITY;
ALTER TABLE meal_logs ENABLE ROW LEVEL SECURITY;
ALTER TABLE activity_logs ENABLE ROW LEVEL SECURITY;
ALTER TABLE weight_logs ENABLE ROW LEVEL SECURITY;
ALTER TABLE chat_conversations ENABLE ROW LEVEL SECURITY;
ALTER TABLE chat_messages ENABLE ROW LEVEL SECURITY;
ALTER TABLE recommendation_audits ENABLE ROW LEVEL SECURITY;
ALTER TABLE user_consents ENABLE ROW LEVEL SECURITY;

-- Profiles table
CREATE TABLE IF NOT EXISTS profiles (
    user_id UUID PRIMARY KEY REFERENCES auth.users(id) ON DELETE CASCADE,
    full_name VARCHAR(100) NOT NULL,
    gender VARCHAR(20) CHECK (gender IN ('male', 'female', 'other', 'prefer_not_to_say')),
    date_of_birth TIMESTAMP WITH TIME ZONE,
    height_cm DECIMAL(5,2) CHECK (height_cm > 0 AND height_cm <= 300),
    weight_kg DECIMAL(6,2) CHECK (weight_kg > 0 AND weight_kg <= 500),
    activity_level VARCHAR(50) NOT NULL DEFAULT 'sedentary' CHECK (activity_level IN ('sedentary', 'lightly_active', 'moderately_active', 'very_active', 'extremely_active')),
    dietary_preference VARCHAR(50) NOT NULL DEFAULT 'omnivore' CHECK (dietary_preference IN ('vegetarian', 'vegan', 'non_vegetarian', 'egg_loving', 'omnivore', 'other')),
    meal_frequency VARCHAR(20) NOT NULL DEFAULT 'three' CHECK (meal_frequency IN ('one', 'two', 'three', 'four', 'five_six')),
    nutrition_goals TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Health Conditions (Master list of known conditions)
CREATE TABLE IF NOT EXISTS health_conditions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name VARCHAR(200) NOT NULL UNIQUE,
    description TEXT,
    category VARCHAR(100),
    clinical_guideline_ref VARCHAR(200),
    last_reviewed TIMESTAMP WITH TIME ZONE,
    reviewed_by VARCHAR(200),
    version VARCHAR(20) DEFAULT '1.0',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- User health conditions (relationship table)
CREATE TABLE IF NOT EXISTS user_health_conditions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES auth.users(id) ON DELETE CASCADE,
    condition_id UUID REFERENCES health_conditions(id) ON DELETE SET NULL,
    condition_name VARCHAR(200) NOT NULL,
    diagnosis_date DATE,
    notes TEXT,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Allergies
CREATE TABLE IF NOT EXISTS allergies (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES auth.users(id) ON DELETE CASCADE,
    allergen_name VARCHAR(200) NOT NULL,
    allergen_type VARCHAR(100),
    severity VARCHAR(50) DEFAULT 'mild' CHECK (severity IN ('mild', 'moderate', 'severe')),
    reaction_notes TEXT,
    confirmed BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Dietary preferences
CREATE TABLE IF NOT EXISTS dietary_preferences (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES auth.users(id) ON DELETE CASCADE,
    preference_type VARCHAR(100) NOT NULL,
    is_custom BOOLEAN DEFAULT FALSE,
    notes TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Food intolerances
CREATE TABLE IF NOT EXISTS food_intolerances (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES auth.users(id) ON DELETE CASCADE,
    food_name VARCHAR(200) NOT NULL,
    intolerance_type VARCHAR(100),
    severity VARCHAR(50) DEFAULT 'mild' CHECK (severity IN ('mild', 'moderate', 'severe')),
    symptoms TEXT,
    notes TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Medical restrictions
CREATE TABLE IF NOT EXISTS medical_restrictions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES auth.users(id) ON DELETE CASCADE,
    restriction_type VARCHAR(100) NOT NULL,
    limit_description TEXT,
    severity VARCHAR(50) DEFAULT 'moderate' CHECK (severity IN ('low', 'moderate', 'high')),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Food items (cached nutrition data)
CREATE TABLE IF NOT EXISTS food_items (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name VARCHAR(300) NOT NULL,
    description TEXT,
    brand VARCHAR(200),
    category VARCHAR(100),
    sub_category VARCHAR(100),
    is_common_food BOOLEAN DEFAULT TRUE,
    source VARCHAR(50) NOT NULL CHECK (source IN ('usda', 'edamam', 'indian_dataset', 'user_generated')),
    provider_id VARCHAR(200),
    data_retrieved_date TIMESTAMP WITH TIME ZONE,
    license_info VARCHAR(500),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Food nutrients
CREATE TABLE IF NOT EXISTS food_nutrients (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    food_item_id UUID NOT NULL REFERENCES food_items(id) ON DELETE CASCADE,
    nutrient_name VARCHAR(100) NOT NULL,
    amount DECIMAL(12,4),
    unit VARCHAR(50),
    is_estimated BOOLEAN DEFAULT FALSE,
    source VARCHAR(50) CHECK (source IN ('usda', 'edamam', 'indian_dataset', 'user_generated')),
    provider_nutrient_id VARCHAR(200),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Food source records (for data provenance)
CREATE TABLE IF NOT EXISTS food_source_records (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    provider_name VARCHAR(100) NOT NULL,
    provider_record_id VARCHAR(200) NOT NULL,
    retrieval_date TIMESTAMP WITH TIME ZONE,
    dataset_version VARCHAR(100),
    measurement_basis VARCHAR(200),
    license_info VARCHAR(500),
    UNIQUE(provider_name, provider_record_id)
);

-- Recipes
CREATE TABLE IF NOT EXISTS recipes (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name VARCHAR(300) NOT NULL,
    description TEXT,
    prep_time_minutes INTEGER,
    cook_time_minutes INTEGER,
    total_time_minutes INTEGER,
    servings INTEGER,
    instructions TEXT,
    source VARCHAR(50) CHECK (source IN ('usda', 'edamam', 'indian_dataset', 'user_generated')),
    provider_id VARCHAR(200),
    total_calories DECIMAL(10,2),
    total_protein_g DECIMAL(10,2),
    total_carbs_g DECIMAL(10,2),
    total_fat_g DECIMAL(10,2),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Recipe ingredients
CREATE TABLE IF NOT EXISTS recipe_ingredients (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    recipe_id UUID NOT NULL REFERENCES recipes(id) ON DELETE CASCADE,
    food_item_id UUID REFERENCES food_items(id) ON DELETE SET NULL,
    quantity DECIMAL(10,4) NOT NULL,
    unit VARCHAR(50) NOT NULL,
    order_index INTEGER,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Meal plans
CREATE TABLE IF NOT EXISTS meal_plans (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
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
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Meal plan items
CREATE TABLE IF NOT EXISTS meal_plan_items (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    meal_plan_id UUID NOT NULL REFERENCES meal_plans(id) ON DELETE CASCADE,
    meal_type VARCHAR(50) NOT NULL CHECK (meal_type IN ('breakfast', 'mid_morning_snack', 'lunch', 'evening_snack', 'dinner')),
    food_item_id UUID REFERENCES food_items(id) ON DELETE SET NULL,
    food_name VARCHAR(300) NOT NULL,
    portion_grams DECIMAL(8,2),
    calories DECIMAL(10,2),
    protein_g DECIMAL(10,2),
    carbs_g DECIMAL(10,2),
    fat_g DECIMAL(10,2),
    preparation_instructions TEXT,
    preparation_notes TEXT,
    is_alternative BOOLEAN DEFAULT FALSE,
    alternative_to VARCHAR(200),
    safety_warning TEXT,
    order_index INTEGER,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Meal logs (actual consumption)
CREATE TABLE IF NOT EXISTS meal_logs (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES auth.users(id) ON DELETE CASCADE,
    meal_plan_item_id UUID REFERENCES meal_plan_items(id) ON DELETE SET NULL,
    food_name VARCHAR(300) NOT NULL,
    portion_grams DECIMAL(8,2),
    consumed_at TIMESTAMP WITH TIME ZONE NOT NULL,
    notes TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Activity logs
CREATE TABLE IF NOT EXISTS activity_logs (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES auth.users(id) ON DELETE CASCADE,
    activity_type VARCHAR(50) NOT NULL CHECK (activity_type IN ('cardio', 'strength', 'flexibility', 'balance', 'walking', 'running', 'cycling', 'swimming', 'yoga', 'pilates', 'other')),
    duration_minutes INTEGER NOT NULL,
    intensity VARCHAR(50) DEFAULT 'moderate' CHECK (intensity IN ('low', 'moderate', 'high')),
    distance_km DECIMAL(8,2),
    calories_burned DECIMAL(10,2),
    notes TEXT,
    activity_date DATE NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Weight logs
CREATE TABLE IF NOT EXISTS weight_logs (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES auth.users(id) ON DELETE CASCADE,
    weight_kg DECIMAL(6,2) NOT NULL,
    logged_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    notes TEXT,
    UNIQUE(user_id, logged_at)
);

-- Chat conversations
CREATE TABLE IF NOT EXISTS chat_conversations (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES auth.users(id) ON DELETE CASCADE,
    title VARCHAR(200),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Chat messages
CREATE TABLE IF NOT EXISTS chat_messages (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    conversation_id UUID NOT NULL REFERENCES chat_conversations(id) ON DELETE CASCADE,
    role VARCHAR(20) NOT NULL CHECK (role IN ('user', 'assistant', 'system')),
    content TEXT NOT NULL,
    tokens_used INTEGER,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Recommendation audits (for safety tracking)
CREATE TABLE IF NOT EXISTS recommendation_audits (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES auth.users(id) ON DELETE CASCADE,
    recommendation_type VARCHAR(50) NOT NULL,
    recommendation_id VARCHAR(200),
    safety_check_performed BOOLEAN DEFAULT TRUE,
    safety_check_result VARCHAR(20) CHECK (safety_check_result IN ('safe', 'caution', 'escalate')),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- User consents
CREATE TABLE IF NOT EXISTS user_consents (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES auth.users(id) ON DELETE CASCADE,
    consent_type VARCHAR(100) NOT NULL,
    granted BOOLEAN NOT NULL,
    granted_at TIMESTAMP WITH TIME ZONE NOT NULL,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    UNIQUE(user_id, consent_type)
);

-- Create indexes for performance
CREATE INDEX IF NOT EXISTS idx_profiles_user_id ON profiles(user_id);
CREATE INDEX IF NOT EXISTS idx_user_health_conditions_user_id ON user_health_conditions(user_id);
CREATE INDEX IF NOT EXISTS idx_allergies_user_id ON allergies(user_id);
CREATE INDEX IF NOT EXISTS idx_meal_plans_user_id ON meal_plans(user_id);
CREATE INDEX IF NOT EXISTS idx_meal_plans_date ON meal_plans(plan_date);
CREATE INDEX IF NOT EXISTS idx_meal_plan_items_meal_plan_id ON meal_plan_items(meal_plan_id);
CREATE INDEX IF NOT EXISTS idx_activity_logs_user_id ON activity_logs(user_id);
CREATE INDEX IF NOT EXISTS idx_activity_logs_date ON activity_logs(activity_date);
CREATE INDEX IF NOT EXISTS idx_weight_logs_user_id ON weight_logs(user_id);
CREATE INDEX IF NOT EXISTS idx_chat_conversations_user_id ON chat_conversations(user_id);
CREATE INDEX IF NOT EXISTS idx_chat_messages_conversation_id ON chat_messages(conversation_id);
CREATE INDEX IF NOT EXISTS idx_food_items_name ON food_items(name);
CREATE INDEX IF NOT EXISTS idx_food_items_source ON food_items(source);
CREATE INDEX IF NOT EXISTS idx_recommendation_audits_user_id ON recommendation_audits(user_id);

-- Add check constraints for UUIDs
ALTER TABLE profiles ADD CONSTRAINT uuids_if_not_exists CHECK (user_id IS NOT NULL);
ALTER TABLE user_health_conditions ADD CONSTRAINT uuids_if_not_exists CHECK (user_id IS NOT NULL);
ALTER TABLE allergies ADD CONSTRAINT uuids_if_not_exists CHECK (user_id IS NOT NULL);

COMMENT ON TABLE profiles IS 'User profile information for personalized recommendations';
COMMENT ON TABLE health_conditions IS 'Catalog of health conditions for clinical reference';
COMMENT ON TABLE user_health_conditions IS 'User's diagnosed health conditions';
COMMENT ON TABLE allergies IS 'User's food allergies';
COMMENT ON TABLE meal_plans IS 'AI-generated meal plans';
COMMENT ON TABLE activity_logs IS 'User's physical activity logs';
COMMENT ON TABLE recommendation_audits IS 'Safety audit trail for AI recommendations';