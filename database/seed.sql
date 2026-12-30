-- Illustrative development seed data only. Never use as real market prices.
INSERT INTO markets (name, district, state)
VALUES ('Salem', 'Salem', 'Tamil Nadu')
ON CONFLICT (name, district, state) DO NOTHING;

INSERT INTO flowers (name, default_unit)
VALUES ('Jasmine', 'INR/kg'), ('Marigold', 'INR/kg'), ('Rose', 'INR/kg')
ON CONFLICT (name) DO NOTHING;

-- No price observations are seeded: add verified sourced records before forecasting.
