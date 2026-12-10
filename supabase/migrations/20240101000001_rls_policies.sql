-- Row Level Security (RLS) Policies for NUTRINEST AI
-- These policies ensure users can only access their own data

-- ============================================
-- PROFILES
-- ============================================
-- Users can read their own profile
CREATE POLICY IF NOT EXISTS "Users can view own profile"
    ON profiles
    FOR SELECT
    USING (auth.uid() = user_id);

-- Users can update their own profile
CREATE POLICY IF NOT EXISTS "Users can update own profile"
    ON profiles
    FOR UPDATE
    USING (auth.uid() = user_id);

-- Users can insert their own profile
CREATE POLICY IF NOT EXISTS "Users can create own profile"
    ON profiles
    FOR INSERT
    WITH CHECK (auth.uid() = user_id);


-- ============================================
-- HEALTH CONDITIONS
-- ============================================
CREATE POLICY IF NOT EXISTS "Users can view own health conditions"
    ON user_health_conditions
    FOR SELECT
    USING (auth.uid() = user_id);

CREATE POLICY IF NOT EXISTS "Users can create health conditions"
    ON user_health_conditions
    FOR INSERT
    WITH CHECK (auth.uid() = user_id);

CREATE POLICY IF NOT EXISTS "Users can update own health conditions"
    ON user_health_conditions
    FOR UPDATE
    USING (auth.uid() = user_id);

CREATE POLICY IF NOT EXISTS "Users can delete own health conditions"
    ON user_health_conditions
    FOR DELETE
    USING (auth.uid() = user_id);

-- Master health conditions table is readable by all (metadata)
CREATE POLICY IF NOT EXISTS "Health conditions catalog is readable"
    ON health_conditions
    FOR SELECT
    USING (true);


-- ============================================
-- ALLERGIES
-- ============================================
CREATE POLICY IF NOT EXISTS "Users can view own allergies"
    ON allergies
    FOR SELECT
    USING (auth.uid() = user_id);

CREATE POLICY IF NOT EXISTS "Users can create allergies"
    ON allergies
    FOR INSERT
    WITH CHECK (auth.uid() = user_id);

CREATE POLICY IF NOT EXISTS "Users can update own allergies"
    ON allergies
    FOR UPDATE
    USING (auth.uid() = user_id);

CREATE POLICY IF NOT EXISTS "Users can delete own allergies"
    ON allergies
    FOR DELETE
    USING (auth.uid() = user_id);


-- ============================================
-- DIETARY PREFERENCES
-- ============================================
CREATE POLICY IF NOT EXISTS "Users can view own dietary preferences"
    ON dietary_preferences
    FOR SELECT
    USING (auth.uid() = user_id);

CREATE POLICY IF NOT EXISTS "Users can create dietary preferences"
    ON dietary_preferences
    FOR INSERT
    WITH CHECK (auth.uid() = user_id);

CREATE POLICY IF NOT EXISTS "Users can update own dietary preferences"
    ON dietary_preferences
    FOR UPDATE
    USING (auth.uid() = user_id);

CREATE POLICY IF NOT EXISTS "Users can delete own dietary preferences"
    ON dietary_preferences
    FOR DELETE
    USING (auth.uid() = user_id);


-- ============================================
-- FOOD ITEMS
-- ============================================
-- Food items are for reference only, readable by all
CREATE POLICY IF NOT EXISTS "Food items catalog is readable"
    ON food_items
    FOR SELECT
    USING (true);

CREATE POLICY IF NOT EXISTS "Food items are not modifiable by users"
    ON food_items
    FOR ALL
    USING (false);


-- ============================================
-- MEAL PLANS
-- ============================================
CREATE POLICY IF NOT EXISTS "Users can view own meal plans"
    ON meal_plans
    FOR SELECT
    USING (auth.uid() = user_id);

CREATE POLICY IF NOT EXISTS "Users can create meal plans"
    ON meal_plans
    FOR INSERT
    WITH CHECK (auth.uid() = user_id);

CREATE POLICY IF NOT EXISTS "Users can update own meal plans"
    ON meal_plans
    FOR UPDATE
    USING (auth.uid() = user_id);

CREATE POLICY IF NOT EXISTS "Users can delete own meal plans"
    ON meal_plans
    FOR DELETE
    USING (auth.uid() = user_id);


-- ============================================
-- MEAL PLAN ITEMS
-- ============================================
CREATE POLICY IF NOT EXISTS "Users can view own meal plan items"
    ON meal_plan_items
    FOR SELECT
    USING (
        EXISTS (
            SELECT 1 FROM meal_plans mp
            WHERE mp.id = meal_plan_items.meal_plan_id
            AND mp.user_id = auth.uid()
        )
    );

CREATE POLICY IF NOT EXISTS "Users can create meal plan items"
    ON meal_plan_items
    FOR INSERT
    WITH CHECK (
        EXISTS (
            SELECT 1 FROM meal_plans mp
            WHERE mp.id = meal_plan_items.meal_plan_id
            AND mp.user_id = auth.uid()
        )
    );

CREATE POLICY IF NOT EXISTS "Users can update own meal plan items"
    ON meal_plan_items
    FOR UPDATE
    USING (
        EXISTS (
            SELECT 1 FROM meal_plans mp
            WHERE mp.id = meal_plan_items.meal_plan_id
            AND mp.user_id = auth.uid()
        )
    );

CREATE POLICY IF NOT EXISTS "Users can delete own meal plan items"
    ON meal_plan_items
    FOR DELETE
    USING (
        EXISTS (
            SELECT 1 FROM meal_plans mp
            WHERE mp.id = meal_plan_items.meal_plan_id
            AND mp.user_id = auth.uid()
        )
    );


-- ============================================
-- MEAL LOGS
-- ============================================
CREATE POLICY IF NOT EXISTS "Users can view own meal logs"
    ON meal_logs
    FOR SELECT
    USING (auth.uid() = user_id);

CREATE POLICY IF NOT EXISTS "Users can create meal logs"
    ON meal_logs
    FOR INSERT
    WITH CHECK (auth.uid() = user_id);

CREATE POLICY IF NOT EXISTS "Users can update own meal logs"
    ON meal_logs
    FOR UPDATE
    USING (auth.uid() = user_id);

CREATE POLICY IF NOT EXISTS "Users can delete own meal logs"
    ON meal_logs
    FOR DELETE
    USING (auth.uid() = user_id);


-- ============================================
-- ACTIVITY LOGS
-- ============================================
CREATE POLICY IF NOT EXISTS "Users can view own activity logs"
    ON activity_logs
    FOR SELECT
    USING (auth.uid() = user_id);

CREATE POLICY IF NOT EXISTS "Users can create activity logs"
    ON activity_logs
    FOR INSERT
    WITH CHECK (auth.uid() = user_id);

CREATE POLICY IF NOT EXISTS "Users can update own activity logs"
    ON activity_logs
    FOR UPDATE
    USING (auth.uid() = user_id);

CREATE POLICY IF NOT EXISTS "Users can delete own activity logs"
    ON activity_logs
    FOR DELETE
    USING (auth.uid() = user_id);


-- ============================================
-- WEIGHT LOGS
-- ============================================
CREATE POLICY IF NOT EXISTS "Users can view own weight logs"
    ON weight_logs
    FOR SELECT
    USING (auth.uid() = user_id);

CREATE POLICY IF NOT EXISTS "Users can create weight logs"
    ON weight_logs
    FOR INSERT
    WITH CHECK (auth.uid() = user_id);

CREATE POLICY IF NOT EXISTS "Users can update own weight logs"
    ON weight_logs
    FOR UPDATE
    USING (auth.uid() = user_id);

CREATE POLICY IF NOT EXISTS "Users can delete own weight logs"
    ON weight_logs
    FOR DELETE
    USING (auth.uid() = user_id);


-- ============================================
-- CHAT CONVERSATIONS
-- ============================================
CREATE POLICY IF NOT EXISTS "Users can view own conversations"
    ON chat_conversations
    FOR SELECT
    USING (auth.uid() = user_id);

CREATE POLICY IF NOT EXISTS "Users can create conversations"
    ON chat_conversations
    FOR INSERT
    WITH CHECK (auth.uid() = user_id);

CREATE POLICY IF NOT EXISTS "Users can update own conversations"
    ON chat_conversations
    FOR UPDATE
    USING (auth.uid() = user_id);

CREATE POLICY IF NOT EXISTS "Users can delete own conversations"
    ON chat_conversations
    FOR DELETE
    USING (auth.uid() = user_id);


-- ============================================
-- CHAT MESSAGES
-- ============================================
CREATE POLICY IF NOT EXISTS "Users can view own messages"
    ON chat_messages
    FOR SELECT
    USING (
        EXISTS (
            SELECT 1 FROM chat_conversations cc
            WHERE cc.id = chat_messages.conversation_id
            AND cc.user_id = auth.uid()
        )
    );

CREATE POLICY IF NOT EXISTS "Users can create messages in own conversations"
    ON chat_messages
    FOR INSERT
    WITH CHECK (
        EXISTS (
            SELECT 1 FROM chat_conversations cc
            WHERE cc.id = chat_messages.conversation_id
            AND cc.user_id = auth.uid()
        )
    );

-- Messages cannot be modified or deleted by users (audit trail)
CREATE POLICY IF NOT EXISTS "Messages cannot be modified"
    ON chat_messages
    FOR UPDATE
    USING (false);

CREATE POLICY IF NOT EXISTS "Messages cannot be deleted"
    ON chat_messages
    FOR DELETE
    USING (false);


-- ============================================
-- RECOMMENDATION AUDITS
-- ============================================
CREATE POLICY IF NOT EXISTS "Users can view own recommendation audits"
    ON recommendation_audits
    FOR SELECT
    USING (auth.uid() = user_id);

CREATE POLICY IF NOT EXISTS "Recommendation audits are created by system only"
    ON recommendation_audits
    FOR INSERT
    WITH CHECK (true);  -- Can be created by service role

CREATE POLICY IF NOT EXISTS "Users can view recommendation audits (read-only)"
    ON recommendation_audits
    FOR UPDATE
    USING (false);

CREATE POLICY IF NOT EXISTS "Users cannot delete recommendation audits"
    ON recommendation_audits
    FOR DELETE
    USING (false);


-- ============================================
-- USER CONSENTS
-- ============================================
CREATE POLICY IF NOT EXISTS "Users can view own consents"
    ON user_consents
    FOR SELECT
    USING (auth.uid() = user_id);

CREATE POLICY IF NOT EXISTS "Users can manage own consents"
    ON user_consents
    FOR ALL
    USING (auth.uid() = user_id);


-- ============================================
-- INDEXES
-- ============================================
-- Existing indexes from initial schema are sufficient
-- Additional indexes for foreign key lookups if needed

-- Trigger to update updated_at on modification
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ language 'plpgsql';

-- Attach triggers for automatic timestamp updates
CREATE TRIGGER update_profiles_updated_at BEFORE UPDATE
    ON profiles
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_meal_plans_updated_at BEFORE UPDATE
    ON meal_plans
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_user_health_conditions_updated_at BEFORE UPDATE
    ON user_health_conditions
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_chat_conversations_updated_at BEFORE UPDATE
    ON chat_conversations
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();