-- Seed script: whitelist contacts
-- Replace the numbers below with real WhatsApp numbers (without @c.us suffix)
-- Run against the whatsapp_agent database:
--   docker exec -i autonomous-whatsapp-agent-postgres-1 psql -U postgres -d whatsapp_agent < seed_whitelist.sql

INSERT INTO contacts (wa_number, name, whitelisted) VALUES
    ('919XXXXXXXXX', 'Contact 1', TRUE),
    ('918XXXXXXXXX', 'Contact 2', TRUE),
    ('919XXXXXXXXX', 'Contact 3', TRUE)
ON CONFLICT (wa_number) DO UPDATE SET whitelisted = TRUE;
