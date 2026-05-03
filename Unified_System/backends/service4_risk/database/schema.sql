"""
Database Schema for Privacy Risk Analyzer
Stores breach data, leaked credentials, and search history
"""

-- ============================================================================
-- TABLE: breaches
-- Stores information about data breaches
-- ============================================================================
CREATE TABLE IF NOT EXISTS breaches (
    breach_id SERIAL PRIMARY KEY,
    name VARCHAR(255) UNIQUE NOT NULL,
    title VARCHAR(500),
    domain VARCHAR(255),
    breach_date DATE,
    added_date TIMESTAMP,
    modified_date TIMESTAMP,
    pwn_count INTEGER DEFAULT 0,
    description TEXT,
    data_classes TEXT[],  -- Array of leaked data types
    is_verified BOOLEAN DEFAULT FALSE,
    is_fabricated BOOLEAN DEFAULT FALSE,
    is_sensitive BOOLEAN DEFAULT FALSE,
    is_retired BOOLEAN DEFAULT FALSE,
    is_spam_list BOOLEAN DEFAULT FALSE,
    logo_path VARCHAR(500),
    source VARCHAR(100),  -- hibp, pastebin, github, darkweb
    source_url TEXT,
    
    -- Analysis results
    sensitivity_level VARCHAR(50),
    risk_score DECIMAL(5,2),
    risk_level VARCHAR(50),
    pii_count INTEGER DEFAULT 0,
    
    -- Metadata
    crawled_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    analyzed_at TIMESTAMP,
    raw_data JSONB,  -- Store original JSON
    
    CONSTRAINT valid_risk_score CHECK (risk_score >= 0 AND risk_score <= 100)
);

CREATE INDEX idx_breaches_name ON breaches(name);
CREATE INDEX idx_breaches_date ON breaches(breach_date);
CREATE INDEX idx_breaches_source ON breaches(source);
CREATE INDEX idx_breaches_risk ON breaches(risk_score DESC);
CREATE INDEX idx_breaches_domain ON breaches(domain);


-- ============================================================================
-- TABLE: leaked_credentials
-- Stores individual leaked credentials and PII
-- ============================================================================
CREATE TABLE IF NOT EXISTS leaked_credentials (
    credential_id SERIAL PRIMARY KEY,
    breach_id INTEGER REFERENCES breaches(breach_id) ON DELETE CASCADE,
    
    -- Personal identifiers (hashed for privacy)
    email_hash VARCHAR(64),  -- SHA256 hash
    username_hash VARCHAR(64),
    phone_hash VARCHAR(64),
    ssn_hash VARCHAR(64),
    credit_card_hash VARCHAR(64),
    
    -- Original data (encrypted - only for authorized searches)
    email_encrypted BYTEA,
    username_encrypted BYTEA,
    phone_encrypted BYTEA,
    
    -- PII types found
    pii_types TEXT[],
    
    -- Additional context
    password_hash VARCHAR(128),  -- From breach
    ip_address INET,
    location VARCHAR(255),
    additional_data JSONB,
    
    -- Metadata
    discovered_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    CONSTRAINT unique_email_breach UNIQUE(email_hash, breach_id)
);

CREATE INDEX idx_creds_email ON leaked_credentials(email_hash);
CREATE INDEX idx_creds_username ON leaked_credentials(username_hash);
CREATE INDEX idx_creds_phone ON leaked_credentials(phone_hash);
CREATE INDEX idx_creds_breach ON leaked_credentials(breach_id);


-- ============================================================================
-- TABLE: search_queries
-- Logs user searches for audit and analytics
-- ============================================================================
CREATE TABLE IF NOT EXISTS search_queries (
    query_id SERIAL PRIMARY KEY,
    query_type VARCHAR(50),  -- email, phone, username, bulk
    query_hash VARCHAR(64),  -- Hash of searched data
    results_found INTEGER DEFAULT 0,
    breaches_matched INTEGER DEFAULT 0,
    search_timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    ip_address INET,
    user_agent TEXT,
    session_id VARCHAR(100)
);

CREATE INDEX idx_queries_timestamp ON search_queries(search_timestamp DESC);
CREATE INDEX idx_queries_hash ON search_queries(query_hash);


-- ============================================================================
-- TABLE: personal_reports
-- Stores generated risk reports for users
-- ============================================================================
CREATE TABLE IF NOT EXISTS personal_reports (
    report_id SERIAL PRIMARY KEY,
    query_hash VARCHAR(64) NOT NULL,  -- Links to search query
    
    -- Report data
    total_breaches_found INTEGER DEFAULT 0,
    total_pii_exposed INTEGER DEFAULT 0,
    risk_score DECIMAL(5,2),
    risk_level VARCHAR(50),
    
    -- Breach details
    breaches_critical INTEGER DEFAULT 0,
    breaches_high INTEGER DEFAULT 0,
    breaches_medium INTEGER DEFAULT 0,
    breaches_low INTEGER DEFAULT 0,
    
    -- PII exposed
    exposed_emails INTEGER DEFAULT 0,
    exposed_passwords INTEGER DEFAULT 0,
    exposed_phones INTEGER DEFAULT 0,
    exposed_ssn INTEGER DEFAULT 0,
    exposed_credit_cards INTEGER DEFAULT 0,
    
    -- Recommendations
    recommended_actions TEXT[],
    
    -- Full report
    report_json JSONB,
    
    -- Metadata
    generated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    CONSTRAINT valid_report_risk CHECK (risk_score >= 0 AND risk_score <= 100)
);

CREATE INDEX idx_reports_query ON personal_reports(query_hash);
CREATE INDEX idx_reports_timestamp ON personal_reports(generated_at DESC);
CREATE INDEX idx_reports_risk ON personal_reports(risk_score DESC);


-- ============================================================================
-- TABLE: bulk_uploads
-- Tracks bulk Excel file uploads
-- ============================================================================
CREATE TABLE IF NOT EXISTS bulk_uploads (
    upload_id SERIAL PRIMARY KEY,
    filename VARCHAR(500),
    total_records INTEGER DEFAULT 0,
    processed_records INTEGER DEFAULT 0,
    failed_records INTEGER DEFAULT 0,
    status VARCHAR(50),  -- pending, processing, completed, failed
    upload_timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    completed_timestamp TIMESTAMP,
    error_log TEXT,
    results_file_path VARCHAR(500)
);

CREATE INDEX idx_uploads_status ON bulk_uploads(status);
CREATE INDEX idx_uploads_timestamp ON bulk_uploads(upload_timestamp DESC);


-- ============================================================================
-- TABLE: pii_extraction_cache
-- Cache for extracted PII to speed up analysis
-- ============================================================================
CREATE TABLE IF NOT EXISTS pii_extraction_cache (
    cache_id SERIAL PRIMARY KEY,
    content_hash VARCHAR(64) UNIQUE NOT NULL,
    pii_types TEXT[],
    pii_data JSONB,
    extraction_timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_cache_hash ON pii_extraction_cache(content_hash);


-- ============================================================================
-- VIEWS FOR REPORTING
-- ============================================================================

-- View: High-risk breaches summary
CREATE OR REPLACE VIEW high_risk_breaches AS
SELECT 
    name,
    breach_date,
    pwn_count,
    risk_score,
    risk_level,
    sensitivity_level,
    source
FROM breaches
WHERE risk_score >= 80
ORDER BY risk_score DESC, pwn_count DESC;


-- View: Recent breach activity
CREATE OR REPLACE VIEW recent_breaches AS
SELECT 
    name,
    breach_date,
    pwn_count,
    risk_score,
    data_classes,
    source,
    crawled_at
FROM breaches
WHERE breach_date >= CURRENT_DATE - INTERVAL '1 year'
ORDER BY breach_date DESC;


-- View: Search statistics
CREATE OR REPLACE VIEW search_statistics AS
SELECT 
    DATE(search_timestamp) as search_date,
    COUNT(*) as total_searches,
    SUM(results_found) as total_results,
    AVG(breaches_matched) as avg_breaches_per_search,
    COUNT(DISTINCT query_hash) as unique_queries
FROM search_queries
GROUP BY DATE(search_timestamp)
ORDER BY search_date DESC;


-- ============================================================================
-- FUNCTIONS
-- ============================================================================

-- Function: Get breach count for email hash
CREATE OR REPLACE FUNCTION get_breach_count_for_email(email_sha256 VARCHAR)
RETURNS INTEGER AS $$
    SELECT COUNT(DISTINCT breach_id)
    FROM leaked_credentials
    WHERE email_hash = email_sha256;
$$ LANGUAGE SQL;


-- Function: Calculate user risk score
CREATE OR REPLACE FUNCTION calculate_user_risk(email_sha256 VARCHAR)
RETURNS DECIMAL AS $$
    SELECT COALESCE(AVG(b.risk_score), 0)
    FROM leaked_credentials lc
    JOIN breaches b ON lc.breach_id = b.breach_id
    WHERE lc.email_hash = email_sha256;
$$ LANGUAGE SQL;


-- ============================================================================
-- INITIAL DATA
-- ============================================================================

-- Insert data source types
CREATE TABLE IF NOT EXISTS data_sources (
    source_id SERIAL PRIMARY KEY,
    source_name VARCHAR(100) UNIQUE NOT NULL,
    source_url TEXT,
    is_active BOOLEAN DEFAULT TRUE,
    last_crawled TIMESTAMP,
    total_breaches_collected INTEGER DEFAULT 0
);

INSERT INTO data_sources (source_name, source_url) VALUES
    ('haveibeenpwned', 'https://haveibeenpwned.com/api/v3'),
    ('pastebin', 'https://pastebin.com'),
    ('github', 'https://github.com'),
    ('darkweb', 'tor://onion')
ON CONFLICT (source_name) DO NOTHING;


-- ============================================================================
-- SECURITY GRANTS (Configure as needed)
-- ============================================================================

-- Example: Create read-only user for analytics
-- CREATE USER analytics_user WITH PASSWORD 'secure_password';
-- GRANT SELECT ON ALL TABLES IN SCHEMA public TO analytics_user;

-- Example: Create search user with limited access
-- CREATE USER search_user WITH PASSWORD 'secure_password';
-- GRANT SELECT ON breaches, leaked_credentials TO search_user;
-- GRANT INSERT ON search_queries, personal_reports TO search_user;
