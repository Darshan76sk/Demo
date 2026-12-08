-- MarketMate AI MySQL Database Schema
CREATE DATABASE IF NOT EXISTS marketmate_ai CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE marketmate_ai;

CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    full_name VARCHAR(120) NOT NULL,
    email VARCHAR(160) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    email_notifications TINYINT(1) NOT NULL DEFAULT 1,
    weekly_digest TINYINT(1) NOT NULL DEFAULT 1,
    default_language VARCHAR(40) NOT NULL DEFAULT 'English',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS business_profiles (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL UNIQUE,
    business_name VARCHAR(160) NOT NULL,
    business_category VARCHAR(100) NOT NULL,
    business_description TEXT NOT NULL,
    location VARCHAR(160) NOT NULL,
    contact_email VARCHAR(160) DEFAULT '',
    contact_phone VARCHAR(40) DEFAULT '',
    website_url VARCHAR(255) DEFAULT '',
    target_audience TEXT NOT NULL,
    instagram_url VARCHAR(255) DEFAULT '',
    facebook_url VARCHAR(255) DEFAULT '',
    whatsapp_number VARCHAR(40) DEFAULT '',
    linkedin_url VARCHAR(255) DEFAULT '',
    logo_path VARCHAR(255) DEFAULT '',
    monthly_budget DECIMAL(12, 2) DEFAULT 5000.00,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS products (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    business_id INT NOT NULL,
    name VARCHAR(160) NOT NULL,
    category VARCHAR(100) NOT NULL DEFAULT 'General',
    price DECIMAL(10, 2) NOT NULL DEFAULT 0.00,
    description TEXT NOT NULL,
    target_audience VARCHAR(255) NOT NULL DEFAULT 'Local customers',
    image_path VARCHAR(255) DEFAULT '',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (business_id) REFERENCES business_profiles(id) ON DELETE CASCADE
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS generated_content (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    business_id INT NOT NULL,
    product_name VARCHAR(160) NOT NULL,
    platform VARCHAR(50) NOT NULL,
    content_type VARCHAR(80) NOT NULL,
    objective VARCHAR(160) NOT NULL,
    language VARCHAR(50) NOT NULL DEFAULT 'English',
    tone VARCHAR(60) NOT NULL,
    headline VARCHAR(255) NOT NULL,
    caption TEXT NOT NULL,
    promotional_description TEXT NOT NULL,
    ad_copy TEXT NOT NULL,
    hashtags TEXT NOT NULL,
    cta TEXT NOT NULL,
    festival_angle TEXT DEFAULT '',
    source_model VARCHAR(80) NOT NULL DEFAULT 'gemini-2.5-flash',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (business_id) REFERENCES business_profiles(id) ON DELETE CASCADE
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS marketing_campaigns (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    business_id INT NOT NULL,
    campaign_name VARCHAR(180) NOT NULL,
    product_name VARCHAR(160) NOT NULL,
    product_price DECIMAL(10, 2) DEFAULT 0.00,
    objective VARCHAR(160) NOT NULL,
    target_audience VARCHAR(255) NOT NULL,
    channels VARCHAR(255) NOT NULL,
    strategy TEXT NOT NULL,
    promotional_ideas TEXT NOT NULL,
    budget DECIMAL(12, 2) NOT NULL DEFAULT 0.00,
    duration_days INT NOT NULL DEFAULT 14,
    expected_kpis TEXT NOT NULL,
    status VARCHAR(30) NOT NULL DEFAULT 'Planned',
    data_source VARCHAR(30) NOT NULL DEFAULT 'User Created',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (business_id) REFERENCES business_profiles(id) ON DELETE CASCADE
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS customer_segments (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    business_id INT NOT NULL,
    segment_name VARCHAR(140) NOT NULL,
    segment_type VARCHAR(80) NOT NULL,
    interests TEXT NOT NULL,
    buying_behaviour TEXT NOT NULL,
    customer_needs TEXT NOT NULL,
    recommended_channels VARCHAR(255) NOT NULL,
    marketing_strategy TEXT NOT NULL,
    estimated_share INT NOT NULL DEFAULT 25,
    source_type VARCHAR(40) NOT NULL DEFAULT 'AI Generated',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (business_id) REFERENCES business_profiles(id) ON DELETE CASCADE
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS customer_records (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    business_id INT NOT NULL,
    customer_label VARCHAR(120) NOT NULL,
    age_group VARCHAR(40) NOT NULL,
    occupation_group VARCHAR(80) NOT NULL,
    location_area VARCHAR(120) DEFAULT '',
    avg_spend DECIMAL(10, 2) DEFAULT 0.00,
    purchase_frequency VARCHAR(60) DEFAULT 'Monthly',
    preferred_channel VARCHAR(80) DEFAULT 'Instagram',
    interests VARCHAR(255) DEFAULT '',
    data_origin VARCHAR(40) NOT NULL DEFAULT 'Manual Entry',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (business_id) REFERENCES business_profiles(id) ON DELETE CASCADE
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS promotional_offers (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    business_id INT NOT NULL,
    product_name VARCHAR(160) NOT NULL,
    offer_type VARCHAR(80) NOT NULL,
    offer_title VARCHAR(180) NOT NULL,
    discount_value VARCHAR(80) NOT NULL,
    description TEXT NOT NULL,
    target_audience VARCHAR(200) NOT NULL,
    validity_period VARCHAR(100) NOT NULL,
    marketing_objective VARCHAR(180) NOT NULL,
    recommendation_reason TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (business_id) REFERENCES business_profiles(id) ON DELETE CASCADE
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS campaign_performance (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    business_id INT NOT NULL,
    campaign_id INT DEFAULT NULL,
    campaign_name VARCHAR(180) NOT NULL,
    report_month VARCHAR(20) NOT NULL,
    platform VARCHAR(60) NOT NULL,
    reach INT NOT NULL DEFAULT 0,
    impressions INT NOT NULL DEFAULT 0,
    clicks INT NOT NULL DEFAULT 0,
    leads INT NOT NULL DEFAULT 0,
    conversions INT NOT NULL DEFAULT 0,
    spend DECIMAL(12, 2) NOT NULL DEFAULT 0.00,
    revenue DECIMAL(12, 2) NOT NULL DEFAULT 0.00,
    data_label VARCHAR(40) NOT NULL DEFAULT 'Manual Entry',
    recorded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (business_id) REFERENCES business_profiles(id) ON DELETE CASCADE,
    FOREIGN KEY (campaign_id) REFERENCES marketing_campaigns(id) ON DELETE SET NULL
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS ai_recommendations (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    business_id INT NOT NULL,
    performance_summary TEXT NOT NULL,
    successful_campaigns TEXT NOT NULL,
    poor_campaigns TEXT NOT NULL,
    identified_issues TEXT NOT NULL,
    audience_recommendations TEXT NOT NULL,
    content_recommendations TEXT NOT NULL,
    platform_recommendations TEXT NOT NULL,
    budget_adjustments TEXT NOT NULL,
    strategy_improvements TEXT NOT NULL,
    future_opportunities TEXT NOT NULL,
    analyzed_campaigns_count INT NOT NULL DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (business_id) REFERENCES business_profiles(id) ON DELETE CASCADE
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS notifications (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    title VARCHAR(160) NOT NULL,
    message TEXT NOT NULL,
    category VARCHAR(40) NOT NULL DEFAULT 'info',
    is_read TINYINT(1) NOT NULL DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
) ENGINE=InnoDB;
