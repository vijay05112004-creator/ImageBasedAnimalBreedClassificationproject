CREATE TABLE IF NOT EXISTS users (
  id SERIAL PRIMARY KEY,
  name VARCHAR(120) NOT NULL,
  email VARCHAR(180) UNIQUE NOT NULL,
  password_hash VARCHAR(255) NOT NULL,
  role VARCHAR(30) NOT NULL CHECK (role IN ('admin', 'flw', 'owner')),
  aadhaar_number VARCHAR(12) UNIQUE,
  mobile_number VARCHAR(15),
  address TEXT,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE VIEW owners AS
SELECT id, name, aadhaar_number, mobile_number, address, created_at
FROM users
WHERE role = 'owner';

CREATE TABLE IF NOT EXISTS animals (
  animal_id VARCHAR(40) PRIMARY KEY,
  owner_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  species VARCHAR(20) NOT NULL CHECK (species IN ('Cow', 'Buffalo')),
  breed VARCHAR(80) NOT NULL,
  gender VARCHAR(20) NOT NULL,
  dob DATE,
  color VARCHAR(80),
  marks TEXT,
  image_path VARCHAR(255),
  confidence_score DOUBLE PRECISION,
  latitude DOUBLE PRECISION,
  longitude DOUBLE PRECISION,
  district VARCHAR(120),
  qr_code_path VARCHAR(255),
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS vaccinations (
  id SERIAL PRIMARY KEY,
  animal_id VARCHAR(40) NOT NULL REFERENCES animals(animal_id) ON DELETE CASCADE,
  vaccine_name VARCHAR(120) NOT NULL,
  vaccine_type VARCHAR(80) NOT NULL,
  date_administered DATE NOT NULL,
  batch_number VARCHAR(80),
  next_due_date DATE,
  veterinarian VARCHAR(120),
  notes TEXT,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS breeding_records (
  id SERIAL PRIMARY KEY,
  female_animal_id VARCHAR(40) NOT NULL REFERENCES animals(animal_id) ON DELETE CASCADE,
  male_animal_id VARCHAR(40) REFERENCES animals(animal_id) ON DELETE SET NULL,
  breeding_date DATE NOT NULL,
  method VARCHAR(40) NOT NULL CHECK (method IN ('Natural', 'Artificial Insemination')),
  technician_name VARCHAR(120),
  expected_delivery_date DATE,
  ai_details TEXT,
  pregnancy_status VARCHAR(40) DEFAULT 'pending',
  notes TEXT,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS health_reports (
  id SERIAL PRIMARY KEY,
  animal_id VARCHAR(40) NOT NULL REFERENCES animals(animal_id) ON DELETE CASCADE,
  issue_type VARCHAR(120) NOT NULL,
  date_reported DATE NOT NULL,
  symptoms TEXT NOT NULL,
  treatment_given TEXT,
  veterinarian VARCHAR(120),
  recovery_status VARCHAR(40) DEFAULT 'under_treatment',
  notes TEXT,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS schemes (
  id SERIAL PRIMARY KEY,
  name VARCHAR(160) NOT NULL,
  eligibility TEXT NOT NULL,
  amount VARCHAR(80),
  breed_filter VARCHAR(80),
  location_filter VARCHAR(120),
  requires_vaccination BOOLEAN DEFAULT FALSE,
  requires_ai_record BOOLEAN DEFAULT FALSE,
  status VARCHAR(40) DEFAULT 'active',
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS timeline_events (
  id SERIAL PRIMARY KEY,
  animal_id VARCHAR(40) NOT NULL REFERENCES animals(animal_id) ON DELETE CASCADE,
  event_type VARCHAR(80) NOT NULL,
  title VARCHAR(160) NOT NULL,
  description TEXT,
  event_date TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  source_id VARCHAR(80),
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_animals_owner ON animals(owner_id);
CREATE INDEX IF NOT EXISTS idx_animals_breed ON animals(breed);
CREATE INDEX IF NOT EXISTS idx_animals_district ON animals(district);
CREATE INDEX IF NOT EXISTS idx_vaccinations_due ON vaccinations(next_due_date);
CREATE INDEX IF NOT EXISTS idx_breeding_delivery ON breeding_records(expected_delivery_date);
CREATE INDEX IF NOT EXISTS idx_health_issue ON health_reports(issue_type);
