import asyncpg
from typing import Optional
from app.config import DATABASE_URL

_pool: Optional[asyncpg.Pool] = None

CREATE_TABLES_SQL = """
CREATE TABLE IF NOT EXISTS contacts (
    id SERIAL PRIMARY KEY,
    wa_number VARCHAR(50) UNIQUE NOT NULL,
    name TEXT,
    whitelisted BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT now()
);

CREATE TABLE IF NOT EXISTS messages (
    id SERIAL PRIMARY KEY,
    contact_id INTEGER REFERENCES contacts(id),
    role VARCHAR(10) NOT NULL,
    content TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT now()
);

CREATE TABLE IF NOT EXISTS escalations (
    id SERIAL PRIMARY KEY,
    contact_id INTEGER REFERENCES contacts(id),
    incoming_message TEXT NOT NULL,
    draft_reply TEXT,
    status VARCHAR(20) DEFAULT 'pending',
    resolved_at TIMESTAMP,
    created_at TIMESTAMP DEFAULT now()
);

CREATE TABLE IF NOT EXISTS bot_state (
    id SERIAL PRIMARY KEY,
    key VARCHAR(50) UNIQUE NOT NULL,
    value TEXT NOT NULL
);

INSERT INTO bot_state (key, value) VALUES ('paused', 'false')
ON CONFLICT (key) DO NOTHING;
"""


async def init_db():
    global _pool
    _pool = await asyncpg.create_pool(DATABASE_URL, min_size=1, max_size=5)
    async with _pool.acquire() as conn:
        await conn.execute(CREATE_TABLES_SQL)


async def get_pool() -> asyncpg.Pool:
    if _pool is None:
        raise RuntimeError("Database pool not initialized. Call init_db() first.")
    return _pool


async def get_contact_by_number(wa_number: str) -> Optional[dict]:
    pool = await get_pool()
    async with pool.acquire() as conn:
        row = await conn.fetchrow(
            "SELECT id, wa_number, name, whitelisted FROM contacts WHERE wa_number = $1",
            wa_number,
        )
        return dict(row) if row else None


async def get_or_create_contact(wa_number: str, name: Optional[str] = None) -> dict:
    pool = await get_pool()
    async with pool.acquire() as conn:
        row = await conn.fetchrow(
            "SELECT id, wa_number, name, whitelisted FROM contacts WHERE wa_number = $1",
            wa_number,
        )
        if row:
            return dict(row)
        row = await conn.fetchrow(
            "INSERT INTO contacts (wa_number, name) VALUES ($1, $2) RETURNING id, wa_number, name, whitelisted",
            wa_number, name or wa_number,
        )
        return dict(row)


async def save_message(contact_id: int, role: str, content: str):
    pool = await get_pool()
    async with pool.acquire() as conn:
        await conn.execute(
            "INSERT INTO messages (contact_id, role, content) VALUES ($1, $2, $3)",
            contact_id, role, content,
        )


async def fetch_last_n_messages(contact_id: int, n: int = 15) -> list[dict]:
    pool = await get_pool()
    async with pool.acquire() as conn:
        rows = await conn.fetch(
            "SELECT role, content FROM messages WHERE contact_id = $1 ORDER BY created_at DESC LIMIT $2",
            contact_id, n,
        )
        rows.reverse()
        return [dict(r) for r in rows]


async def hourly_reply_count(contact_id: int) -> int:
    pool = await get_pool()
    async with pool.acquire() as conn:
        row = await conn.fetchrow(
            "SELECT COUNT(*) as cnt FROM messages WHERE contact_id = $1 AND role = 'assistant' AND created_at > now() - interval '1 hour'",
            contact_id,
        )
        return row["cnt"] if row else 0


async def log_escalation(contact_id: int, incoming_message: str, draft_reply: Optional[str] = None):
    pool = await get_pool()
    async with pool.acquire() as conn:
        await conn.execute(
            "INSERT INTO escalations (contact_id, incoming_message, draft_reply) VALUES ($1, $2, $3)",
            contact_id, incoming_message, draft_reply,
        )


async def is_paused() -> bool:
    pool = await get_pool()
    async with pool.acquire() as conn:
        row = await conn.fetchrow(
            "SELECT value FROM bot_state WHERE key = 'paused'",
        )
        return row["value"] == "true" if row else False


async def set_paused(paused: bool):
    pool = await get_pool()
    async with pool.acquire() as conn:
        await conn.execute(
            "INSERT INTO bot_state (key, value) VALUES ('paused', $1) ON CONFLICT (key) DO UPDATE SET value = EXCLUDED.value",
            "true" if paused else "false",
        )
