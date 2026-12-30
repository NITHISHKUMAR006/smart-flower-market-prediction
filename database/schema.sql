-- PostgreSQL schema for verified flower-market observations and forecasts.
CREATE TABLE IF NOT EXISTS markets (
  id BIGSERIAL PRIMARY KEY,
  name TEXT NOT NULL,
  district TEXT,
  state TEXT NOT NULL DEFAULT 'Tamil Nadu',
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  UNIQUE (name, district, state)
);

CREATE TABLE IF NOT EXISTS flowers (
  id BIGSERIAL PRIMARY KEY,
  name TEXT NOT NULL UNIQUE,
  variety TEXT,
  default_unit TEXT NOT NULL DEFAULT 'INR/kg',
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS price_observations (
  id BIGSERIAL PRIMARY KEY,
  flower_id BIGINT NOT NULL REFERENCES flowers(id),
  market_id BIGINT NOT NULL REFERENCES markets(id),
  observed_on DATE NOT NULL,
  min_price NUMERIC(12,2),
  max_price NUMERIC(12,2),
  modal_price NUMERIC(12,2) NOT NULL CHECK (modal_price > 0),
  arrivals_kg NUMERIC(14,3),
  unit TEXT NOT NULL DEFAULT 'INR/kg',
  source_name TEXT NOT NULL,
  source_url TEXT,
  verified BOOLEAN NOT NULL DEFAULT FALSE,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  UNIQUE (flower_id, market_id, observed_on, source_name),
  CHECK (min_price IS NULL OR min_price > 0),
  CHECK (max_price IS NULL OR max_price > 0),
  CHECK (min_price IS NULL OR max_price IS NULL OR min_price <= max_price)
);

CREATE INDEX IF NOT EXISTS idx_observations_market_flower_date
  ON price_observations (market_id, flower_id, observed_on DESC);

CREATE TABLE IF NOT EXISTS forecast_runs (
  id BIGSERIAL PRIMARY KEY,
  flower_id BIGINT NOT NULL REFERENCES flowers(id),
  market_id BIGINT NOT NULL REFERENCES markets(id),
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  horizon_days SMALLINT NOT NULL CHECK (horizon_days BETWEEN 1 AND 14),
  model_name TEXT NOT NULL,
  validation_mae NUMERIC(12,2),
  data_rows INTEGER NOT NULL,
  forecast_json JSONB NOT NULL,
  explanation TEXT
);

CREATE TABLE IF NOT EXISTS knowledge_documents (
  id BIGSERIAL PRIMARY KEY,
  title TEXT NOT NULL,
  source_name TEXT NOT NULL,
  source_url TEXT,
  published_on DATE,
  content TEXT NOT NULL,
  embedding_ref TEXT,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
