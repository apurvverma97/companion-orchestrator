-- Companion Orchestrator Supabase Schema (Minimal)
-- Run this SQL in your Supabase SQL Editor to create the basic user table

-- Enable necessary extensions
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- ========================================
-- USERS TABLE
-- ========================================
CREATE TABLE IF NOT EXISTS users (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL,  -- Remove foreign key constraint since we use separate databases
    username TEXT,
    email TEXT,
    last_logged_in TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    UNIQUE(user_id)
);

-- ========================================
-- CREATE INDEXES FOR PERFORMANCE
-- ========================================
CREATE INDEX IF NOT EXISTS idx_users_user_id ON users(user_id);
CREATE INDEX IF NOT EXISTS idx_users_email ON users(email);

-- ========================================
-- CREATE UPDATED_AT TRIGGER FUNCTION
-- ========================================
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ language 'plpgsql';

-- ========================================
-- CREATE TRIGGERS FOR UPDATED_AT
-- ========================================
CREATE TRIGGER update_users_updated_at 
    BEFORE UPDATE ON users 
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- ========================================
-- CREATE ROW LEVEL SECURITY (RLS) POLICIES
-- ========================================

-- Enable RLS on users table
ALTER TABLE users ENABLE ROW LEVEL SECURITY;

-- Users can view own record
CREATE POLICY "Users can view own record" ON users
    FOR SELECT USING (auth.uid() = user_id);

-- Users can update own record
CREATE POLICY "Users can update own record" ON users
    FOR UPDATE USING (auth.uid() = user_id);

-- Allow user creation during signup (more permissive)
CREATE POLICY "Allow user creation during signup" ON users
    FOR INSERT WITH CHECK (true);

-- Service role can manage users (for auth service operations)
CREATE POLICY "Service role can manage users" ON users
    FOR ALL USING (auth.role() = 'service_role');

-- ========================================
-- CREATE FUNCTIONS FOR COMMON OPERATIONS
-- ========================================

-- Function to get or create user
CREATE OR REPLACE FUNCTION get_or_create_user(p_user_id UUID, p_email TEXT DEFAULT NULL, p_username TEXT DEFAULT NULL)
RETURNS TABLE (
    id UUID,
    user_id UUID,
    username TEXT,
    email TEXT,
    last_logged_in TIMESTAMP WITH TIME ZONE,
    created_at TIMESTAMP WITH TIME ZONE,
    updated_at TIMESTAMP WITH TIME ZONE
) AS $$
BEGIN
    -- Try to get existing user
    RETURN QUERY
    SELECT 
        u.id,
        u.user_id,
        u.username,
        u.email,
        u.last_logged_in,
        u.created_at,
        u.updated_at
    FROM users u
    WHERE u.user_id = p_user_id;
    
    -- If no user exists, create one
    IF NOT FOUND THEN
        INSERT INTO users (user_id, email, username)
        VALUES (p_user_id, p_email, p_username);
        
        RETURN QUERY
        SELECT 
            u.id,
            u.user_id,
            u.username,
            u.email,
            u.last_logged_in,
            u.created_at,
            u.updated_at
        FROM users u
        WHERE u.user_id = p_user_id;
    END IF;
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

-- Function to update last logged in
CREATE OR REPLACE FUNCTION update_last_logged_in(p_user_id UUID)
RETURNS VOID AS $$
BEGIN
    UPDATE users 
    SET 
        last_logged_in = NOW(),
        updated_at = NOW()
    WHERE user_id = p_user_id;
    
    -- Insert if user doesn't exist
    IF NOT FOUND THEN
        INSERT INTO users (user_id, last_logged_in)
        VALUES (p_user_id, NOW());
    END IF;
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

-- ========================================
-- GRANT PERMISSIONS
-- ========================================
GRANT USAGE ON SCHEMA public TO authenticated;
GRANT ALL ON ALL TABLES IN SCHEMA public TO authenticated;
GRANT ALL ON ALL SEQUENCES IN SCHEMA public TO authenticated;
GRANT EXECUTE ON ALL FUNCTIONS IN SCHEMA public TO authenticated;

-- Grant permissions to service role for auth operations
GRANT USAGE ON SCHEMA public TO service_role;
GRANT ALL ON ALL TABLES IN SCHEMA public TO service_role;
GRANT ALL ON ALL SEQUENCES IN SCHEMA public TO service_role;
GRANT EXECUTE ON ALL FUNCTIONS IN SCHEMA public TO service_role;

-- ========================================
-- COMMENTS FOR DOCUMENTATION
-- ========================================
COMMENT ON TABLE users IS 'Basic user information with login tracking';
COMMENT ON FUNCTION get_or_create_user IS 'Get or create user record';
COMMENT ON FUNCTION update_last_logged_in IS 'Update user last logged in timestamp';
