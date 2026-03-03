# ��� AgentCon NYC: GitHub Copilot Workshop

**Build a City Service Request Tracker with AI-Powered Development**

[![Open in GitHub Codespaces](https://github.com/codespaces/badge.svg)](https://codespaces.new/YOUR-ORG/agentcon_copilot?quickstart=1)

---

## What You'll Build

A **FastAPI-based REST API** for managing city service requests (think 311 — potholes, streetlights, park maintenance). You'll use GitHub Copilot to write code, refactor, test, debug, and integrate Azure OpenAI.

## Workshop Exercises

| # | Exercise | Time | Skills |
|---|----------|------|--------|
| 1 | [Generate Code](docs/exercises/01_generate_code.md) | 10 min | Comment-driven development, Tab to accept |
| 2 | [Refactor & Improve](docs/exercises/02_refactor_improve.md) | 15 min | Copilot Chat, error handling, security |
| 3 | [Tests & Debug](docs/exercises/03_tests_and_debug.md) | 15 min | Test generation, bug hunting |
| 4 | [Azure OpenAI (Bonus)](docs/exercises/04_bonus_azure_openai.md) | 10-15 min | AI integration, agentic patterns |

---

## Quick Start

### Option 1: GitHub Codespaces (Recommended)
Click the button above — everything is pre-configured!

### Option 2: Local Development
```bash
git clone https://github.com/YOUR-ORG/agentcon_copilot.git
cd agentcon_copilot
python -m venv venv
source venv/bin/activate   # macOS/Linux
# venv\Scripts\activate    # Windows
pip install -r requirements.txt
cp .env.sample .env
uvicorn src.main:app --reload
```

Open http://localhost:8000/docs to see the API.

---

## Prerequisites

- **GitHub Copilot** license (Individual, Business, or Enterprise)
- **VS Code** with [Copilot](https://marketplace.visualstudio.com/items?itemName=GitHub.copilot) and [Copilot Chat](https://marketplace.visualstudio.com/items?itemName=GitHub.copilot-chat) extensions
- **Python 3.11+** (pre-installed in Codespaces)
- **Azure OpenAI** resource (Exercise 4 only — optional)

---

## Project Structure

```
src/
├── main.py        ← API endpoints (STARTER — you complete this)
├── crud.py        ← Database operations (STARTER — you complete this)
├── models.py      ← Pydantic data models (complete ✅)
├── database.py    ← SQLite setup (complete ✅)
└── security.py    ← Auth & security patterns (complete ✅)

tests/
├── test_api.py    ← Test suite (STARTER — you complete this)
└── test_data.json ← Sample data

solution/          ← Reference implementations (peek if stuck!)
docs/              ← Workshop guides & exercises
```

---

## Copilot Quick Reference

| Action | Shortcut |
|--------|----------|
| Accept suggestion | `Tab` |
| Dismiss | `Esc` |
| Next suggestion | `Alt + ]` |
| Previous suggestion | `Alt + [` |
| Open Copilot Chat | `Ctrl + Shift + I` |
| Inline chat | `Ctrl + I` |

---

## Documentation

- [Participant Guide](docs/PARTICIPANT_GUIDE.md) — Step-by-step instructions
- [Instructor Runbook](docs/INSTRUCTOR_RUNBOOK.md) — Facilitation guide
- [Security & Compliance](docs/SECURITY_COMPLIANCE.md) — FedRAMP/CJIS guidance
- [Architecture](architecture.md) — Technical design details

---

## Tech Stack

- **Python 3.11** + **FastAPI** — Modern async web framework
- **SQLite** — Zero-config embedded database
- **Pydantic v2** — Data validation and serialization
- **Pytest** — Testing framework
- **Azure OpenAI** — AI integration (bonus exercise)

---

## License

This workshop material is provided for educational purposes at AgentCon NYC.
