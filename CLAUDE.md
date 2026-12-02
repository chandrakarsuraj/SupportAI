# CLAUDE.md

Guidance for Claude Code (and other coding agents) working in this repository.

## Project overview

Automated customer support for **Harbor & Pine**, a fictional home and outdoor seller on Amazon. A backend polls a Gmail inbox, an AI pipeline reads each email, searches a knowledge base, and then either **replies in the Gmail thread** or **hands the email to a human** (label `needs-human`).

It is a full-stack GenAI project: backend, AI pipeline, evals, Docker deployment on a Hostinger VPS, and a small React dashboard. This is a teaching project built step by step from an empty folder. Keep it simple and readable.

### The company (domain context)

| | Inflatable paddle boards | Flat-pack shelving |
|---|---|---|
| Range | 10'6", 11', 12'6" (picked by rider weight) | 3-shelf, 5-shelf, cube 2x2, cube 3x3, each in four finishes |
| Typical emails | "Which size for 90 kg?", "It loses air.", "The pump is missing." | "Panel 4 is cracked.", "Screws are missing.", "Wrong color." |

Most emails have an answer in a short policy document. Rules are written down, so every reply can be checked.

## Core principle

**The model proposes, code decides.**

LLMs classify, draft, and call knowledge-base tools. Plain Python makes the final call on whether to reply or escalate. Never let a model output directly trigger a send without a Python check in between.

## Architecture

```
Gmail inbox
   -> Poller (every 30 to 600 s)
   -> Guards in Python (stop the bot answering itself)
   -> Classify with Haiku (small model)
   -> Agent with knowledge base tools (larger model drafts the answer)
   -> Python decides
        -> Reply in the thread
        -> or label needs-human
Supabase stores everything; FastAPI serves the React dashboard.
```

- **Poller:** asks Gmail for new mail on a fixed interval and labels what it handled.
- **Guards:** deterministic Python checks that run *before* any model call (e.g. skip our own sent mail, auto-replies, loops).
- **Classifier:** small Anthropic model (Haiku) with structured output.
- **Agent:** larger Anthropic model with tools that read the knowledge base, using structured output.
- **Decision step:** Python code applies rules to the model's proposal.
- **Persistence:** every email and every event is saved in Supabase.
- **Dashboard:** small React app, reachable only through an SSH tunnel.

## Tech stack

- **Language/tooling:** Python , `uv`, Node , Git
- **Backend:** FastAPI
- **AI:** GPT model via **langchain** (structured output + tools)
- **Email:** Gmail API with OAuth 2.0
- **Database:** Supabase (events, tickets, messages, knowledge base)
- **Frontend:** React dashboard
- **Deploy:** Docker Compose on a Hostinger VPS (KVM 1 is enough since the DB is on Supabase)

## Intended components

1. Python project (FastAPI + uv) with Gmail OAuth 2.0 access
2. Poller that picks up new mail and labels handled mail
3. Supabase schema: `events`, `tickets`, `messages`, knowledge base
4. AI pipeline: Pydantic AI, structured output, knowledge-base tools
5. Eval set of golden emails that checks every decision
6. Docker Compose deployment with firewall and SSH hardening
7. React dashboard opened through an SSH tunnel

## Repository conventions

> Note: the guide this file is based on names `app/db.py` (with a `start_event` function). The remaining layout is not specified, so keep new modules under `app/` and update this section as the structure settles.

- Backend code lives under `app/`. Database helpers live in `app/db.py`.
- Use `uv` for dependency management (`uv add`, `uv run`, `uv sync`). Do not use bare `pip`.
- Use type hints everywhere; use Pydantic models for all structured data crossing a boundary (LLM output, API payloads, DB rows).
- Keep functions small and explicit. No webhooks, queues, or workflow engines. This build is intentionally simple.
- Log every meaningful step as an event in Supabase so any decision can be traced.

## Rules for the AI pipeline

- Always use **structured output** (Pydantic models) for classifier and agent results.
- The agent must ground answers in the knowledge base via tools. If the knowledge base does not contain the answer, **escalate**, do not guess.
- Python guards run first; model calls never run on the bot's own mail.
- Python makes the final reply-or-escalate decision. Low confidence, unsupported topics, or missing information lead to the `needs-human` label.
- Any change to prompts, models, tools, or decision logic must be checked against the **golden email eval set** before it is considered done.

## Security and secrets

- Never commit secrets: Anthropic API key, Supabase keys, Gmail OAuth client secrets and tokens. Keep them in `.env` (gitignored) and provide a `.env.example` with placeholders.
- Use a **dedicated demo Gmail account**, never a personal inbox.
- The server only makes **outgoing** calls (it polls Gmail). No domain, no reverse proxy, no open web port.
- On the VPS, **nothing is reachable from the internet except SSH from your own IP**. Maintain the firewall and SSH hardening; do not add published ports to the Docker Compose file that would bypass this.
- The dashboard is accessed via an **SSH tunnel** only.

## Deployment

- Docker Compose on a Hostinger VPS.
- Firewall: allow SSH from your IP only; deny everything else inbound.
- SSH hardening: key-based auth, no password login.
- Bind internal services to localhost / the Docker network, not `0.0.0.0` on the public interface.

## Common commands

Adjust these as the project takes shape.

```bash
uv sync                      # install Python deps
uv run uvicorn app.main:app --reload   # run the API locally (entry point may differ)
uv run pytest                # run tests
docker compose up -d --build # run the stack
```

## Working style for coding agents

- The project is built from a step-by-step guide: each step names a file and gives its full code, and each page ends with a check that must pass before moving on. Respect that flow.
- Prefer small, targeted changes. Explain a line, fix an error, or make a small tweak; do not restructure the project unprompted.
- When replacing a file, overwrite the whole file consistently; when appending, add to the end.
- After changes, run the relevant check (tests, eval set, or manual poller run) and report the result.
- If something in the guide is ambiguous or missing, ask rather than invent architecture.

## Out of scope (for this build)

Webhooks, message queues, workflow engines, public domains, reverse proxies, and open web ports. A production version would add these; they are not part of this project.