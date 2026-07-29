# WhatsApp Auto-Reply Agent

An intelligent WhatsApp bot that mimics your personal texting style to auto-reply to close contacts while you're busy. Uses a local LLM (Ollama) for natural, human-like conversations with a safety gatekeeper to escalate sensitive messages.

## Architecture

```
Incoming WhatsApp message
        │
        ▼
  ┌─────────────┐     ┌──────────────┐     ┌───────────┐
  │    WAHA     │────▶│  FastAPI     │────▶│  Ollama   │
  │ (WhatsApp   │     │  Webhook     │     │  (LLM)    │
  │  HTTP API)  │     │  :8000       │     │  :11434   │
  └─────────────┘     └──────┬───────┘     └───────────┘
                             │
                             ▼
                      ┌──────────────┐
                      │  PostgreSQL  │
                      │  :5433       │
                      └──────────────┘
```

## Features

- **Human-like replies** — LLM is prompted to mimic your casual Hinglish/English texting style with delays to avoid detection
- **Safety gatekeeper** — A second LLM call classifies each draft as safe-to-send or escalate-to-human
- **Whitelist only** — Only responds to approved contacts
- **Rate limiting** — Configurable max replies per contact per hour
- **Kill switch** — Text `PAUSE_BOT` to your own number to pause; `RESUME_BOT` to resume
- **Escalation alerts** — Sensitive/intrusive messages are forwarded to you via WhatsApp with the draft
- **Human-like delays** — Randomized reply delays (2–10s) with occasional long "distracted" pauses
- **Conversation memory** — Maintains recent message history for context-aware replies
- **Group message ignore** — Automatically ignores group chat messages
- **Webhook auth** — Optional shared secret to authenticate incoming WAHA webhooks

## Prerequisites

- [Docker](https://docs.docker.com/get-docker/) & [Docker Compose](https://docs.docker.com/compose/install/)
- Python 3.10+
- [Ollama](https://ollama.ai/) installed locally

## Quick Start

### 1. Clone & configure

```bash
git clone https://github.com/Vaibhavraghav108/Wicko.git
cd Wicko
cp .env.example .env
```

Edit `.env` and set your WhatsApp number:

```ini
MY_NUMBER=919XXXXXXXXX
```

### 2. Start infrastructure

```bash
docker compose up -d
```

This starts:
- **PostgreSQL 16** on port `5433`
- **WAHA** (WhatsApp HTTP API) on port `3000`

### 3. Scan QR code

Open `http://localhost:3000` in your browser and scan the QR code with your WhatsApp to link the session.

### 4. Seed whitelisted contacts

Edit `seed_whitelist.sql` with real phone numbers, then run:

```bash
docker exec -i $(docker ps -q -f name=postgres) psql -U postgres -d whatsapp_agent < seed_whitelist.sql
```

### 5. Pull LLM model & start Ollama

```bash
ollama pull qwen2.5:3b
ollama serve
```

> Set `OLLAMA_MODEL` in `.env` to match your preferred model.

### 6. Install Python deps & run

```bash
pip install -r requirements.txt
python -m app.main
```

The agent starts on `http://0.0.0.0:8000`. WAHA forwards incoming messages to `/webhook`.

## Environment Variables

| Variable | Default | Description |
|---|---|---|
| `DATABASE_URL` | `postgresql://postgres:postgres@localhost:5432/whatsapp_agent` | PostgreSQL connection string |
| `WAHA_BASE_URL` | `http://localhost:3000` | WAHA API endpoint |
| `WAHA_SESSION` | `default` | WAHA session name |
| `WAHA_API_KEY` | — | API key for WAHA authentication |
| `OLLAMA_BASE_URL` | `http://localhost:11434` | Ollama server URL |
| `OLLAMA_MODEL` | `qwen2.5:3b` | LLM model name |
| `MY_NUMBER` | — | Your WhatsApp number (for kill switch & notifications) |
| `RATE_LIMIT_PER_HOUR` | `15` | Max auto-replies per contact per hour |
| `MAX_HISTORY` | `15` | Recent messages kept for context |
| `KILL_SWITCH_KEYWORD` | `PAUSE_BOT` | Keyword to pause the bot |
| `WEBHOOK_SECRET` | — | Shared secret to authenticate WAHA webhooks |
| `LONG_PAUSE_PROBABILITY` | `0.03` | Chance of a long "distracted" pause |
| `LONG_PAUSE_MIN_SECONDS` | `60` | Min distracted pause duration |
| `LONG_PAUSE_MAX_SECONDS` | `180` | Max distracted pause duration |

## How It Works

1. **Message received** — WAHA sends a webhook to `POST /webhook`
2. **Filter** — Group messages & non-whitelisted contacts are dropped
3. **Kill switch** — If the message is `PAUSE_BOT`/`RESUME_BOT` from your number, toggle paused state
4. **Rate limit** — Contact's hourly reply count is checked
5. **Generate draft** — Last N messages + style examples + incoming message → LLM generates a draft reply
6. **Gatekeeper** — A second LLM call classifies the draft as `send` or `escalate`
7. **Escalate** — If unsafe, logged to DB and you get a WhatsApp notification with the draft
8. **Send** — If safe, reply is sent after a human-like delay

## Project Structure

```
├── app/
│   ├── main.py          # FastAPI entry point & server
│   ├── config.py        # Environment variable config
│   ├── webhook.py       # Message processing pipeline
│   ├── utils.py         # WAHA API helpers (send, parse, notify)
│   ├── scheduler.py     # Human-like delay simulation
│   ├── chains.py        # LangChain LLM setup
│   ├── prompts.py       # LLM system prompts & gatekeeper rubric
│   └── database.py      # PostgreSQL access layer
├── docker-compose.yml   # Postgres + WAHA services
├── requirements.txt     # Python dependencies
├── seed_whitelist.sql   # Whitelist seed template
├── style_examples.md    # Texting style examples for the LLM
└── .env.example         # Environment template
```

## Style Examples

Edit `style_examples.md` to add your own real WhatsApp messages. The more examples you provide, the better the LLM mimics your tone.

## Kill Switch

When active, the bot drops all incoming messages silently. Toggle by sending `PAUSE_BOT` / `RESUME_BOT` to your own number (must be whitelisted).

## License

MIT
