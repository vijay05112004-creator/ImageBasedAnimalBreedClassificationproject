INSERT INTO schemes (name, eligibility, amount, requires_vaccination, requires_ai_record)
VALUES
  ('National Dairy Development Programme', 'Registered dairy farmers with traceable animal records', 'Variable grant', FALSE, FALSE),
  ('Pashu Kisan Credit Card', 'Animal owner with verified identity and registered cattle or buffalo', 'Credit based on herd size', FALSE, FALSE),
  ('Vaccination Support Scheme', 'Animals with due or completed vaccination records', 'Free or subsidized vaccines', TRUE, FALSE),
  ('Artificial Insemination Subsidy', 'Female animals with artificial insemination breeding record', 'Subsidized AI services', FALSE, TRUE),
  ('Fodder Development Scheme', 'Owners in eligible fodder-scarce districts', 'Seed kits and fodder support', FALSE, FALSE)
ON CONFLICT DO NOTHING;
