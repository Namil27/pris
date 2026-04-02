CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE properties (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    name VARCHAR(150) NOT NULL,
    type VARCHAR(20) NOT NULL CHECK (type IN ('home', 'business')),
    address TEXT,
    area_m2 NUMERIC(10,2),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE energy_readings (
    id SERIAL PRIMARY KEY,
    property_id INTEGER NOT NULL REFERENCES properties(id) ON DELETE CASCADE,
    reading_date DATE NOT NULL,
    consumption_kwh NUMERIC(10,2) NOT NULL,
    cost NUMERIC(10,2),
    source_type VARCHAR(20) DEFAULT 'grid' CHECK (source_type IN ('grid', 'solar', 'mixed')),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE llm_recommendations (
    id SERIAL PRIMARY KEY,
    property_id INTEGER NOT NULL REFERENCES properties(id) ON DELETE CASCADE,
    summary TEXT NOT NULL,
    recommendations_text TEXT NOT NULL,
    estimated_saving_percent NUMERIC(5,2),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE renewable_assessments (
    id SERIAL PRIMARY KEY,
    property_id INTEGER NOT NULL REFERENCES properties(id) ON DELETE CASCADE,
    avg_monthly_kwh NUMERIC(10,2) NOT NULL,
    installation_cost NUMERIC(12,2) NOT NULL,
    estimated_monthly_saving NUMERIC(10,2) NOT NULL,
    payback_months INTEGER NOT NULL,
    llm_conclusion TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
