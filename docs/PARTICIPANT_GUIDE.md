# ÌæØ Participant Guide ‚Äî AgentCon NYC Copilot Workshop

Welcome! This guide walks you through the hands-on exercises step by step.

---

## Ì∫Ä Getting Started

### Option 1: GitHub Codespaces (Recommended)
1. Click the **"Open in Codespace"** button on the repo README
2. Wait for the environment to build (~2 minutes)
3. VS Code will open in your browser with everything pre-installed

### Option 2: Local Development
1. Clone the repository:
   ```bash
   git clone https://github.com/YOUR-ORG/agentcon_copilot.git
   cd agentcon_copilot
   ```
2. Create a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate   # macOS/Linux
   venv\Scripts\activate      # Windows
   ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Copy the environment template:
   ```bash
   cp .env.sample .env
   ```

### Verify Your Setup
```bash
# Start the API
uvicorn src.main:app --reload

# Open http://localhost:8000/docs in your browser
# You should see the Swagger UI with the health check endpoint
```

---

## Ì≥ã Prerequisites
- **GitHub Copilot** license (Individual, Business, or Enterprise)
- **VS Code** with GitHub Copilot and Copilot Chat extensions
- **Python 3.11+** (pre-installed in Codespaces)

---

## ÌøóÔ∏è Project Structure

```
src/
‚îú‚îÄ‚îÄ main.py        ‚Üê FastAPI endpoints (YOU complete this)
‚îú‚îÄ‚îÄ crud.py        ‚Üê Database operations (YOU complete this)
‚îú‚îÄ‚îÄ models.py      ‚Üê Data models (already complete ‚úÖ)
‚îú‚îÄ‚îÄ database.py    ‚Üê SQLite setup (already complete ‚úÖ)
‚îî‚îÄ‚îÄ security.py    ‚Üê Auth patterns (already complete ‚úÖ)

tests/
‚îú‚îÄ‚îÄ test_api.py    ‚Üê Test suite (YOU complete this)
‚îî‚îÄ‚îÄ test_data.json ‚Üê Sample data for reference

solution/          ‚Üê Reference answers (peek if stuck!)
```

---

## Ì¥ë Copilot Tips & Shortcuts

| Action | Shortcut |
|--------|----------|
| Accept suggestion | `Tab` |
| Dismiss suggestion | `Esc` |
| Next suggestion | `Alt + ]` |
| Previous suggestion | `Alt + [` |
| Open Copilot Chat | `Ctrl + Shift + I` |
| Inline chat | `Ctrl + I` |

### Writing Good Prompts for Copilot
- **Be specific**: "Insert a new service request into the database" > "Do the insert"
- **Reference context**: "Using the ServiceRequestCreate model from models.py..."
- **State constraints**: "Use parameterized queries to prevent SQL injection"

---

## Ì≥ù Exercise Walkthrough

### Exercise 1: Generate Code (10 min)
Ì≥Ñ **Full instructions**: [exercises/01_generate_code.md](exercises/01_generate_code.md)

1. Open `src/crud.py`
2. Place your cursor inside `create_request()`
3. Start typing or write a comment describing what the function should do
4. Let Copilot suggest the implementation, then press `Tab` to accept
5. Repeat for `get_request_by_id()`, `get_all_requests()`, `delete_request()`, `count_requests_by_status()`
6. Test by starting the server: `uvicorn src.main:app --reload`

### Exercise 2: Refactor & Improve (15 min)
Ì≥Ñ **Full instructions**: [exercises/02_refactor_improve.md](exercises/02_refactor_improve.md)

1. Open Copilot Chat (`Ctrl + Shift + I`)
2. Ask: "Add error handling with try/except to the CRUD functions"
3. Ask: "Add input validation for email domains"
4. Ask: "Generate Google-style docstrings for all functions"
5. Review each suggestion critically before accepting

### Exercise 3: Tests & Debugging (15 min)
Ì≥Ñ **Full instructions**: [exercises/03_tests_and_debug.md](exercises/03_tests_and_debug.md)

1. Open `tests/test_api.py`
2. Complete the test stubs using Copilot
3. Run tests: `pytest tests/ -v`
4. Find the bug! (Hint: `test_update_request_status` will fail)
5. Use Copilot Chat to debug: paste the error message and ask "Why is this failing?"
6. Fix the bug in `src/crud.py`

### Exercise 4: Azure OpenAI (Bonus, 10-15 min)
Ì≥Ñ **Full instructions**: [exercises/04_bonus_azure_openai.md](exercises/04_bonus_azure_openai.md)

1. Create `src/azure_ai.py`
2. Use Copilot to generate the Azure OpenAI client setup
3. Add a `POST /summarize` endpoint
4. Test with sample data

---

## Ì∂ò Troubleshooting

| Issue | Solution |
|-------|----------|
| Copilot not suggesting | Check license is active; restart VS Code |
| Import errors | Run `pip install -r requirements.txt` |
| Database errors | Delete `*.db` files and restart the server |
| Tests failing | Make sure you completed Exercise 1 first |
| Port 8000 in use | Use `uvicorn src.main:app --reload --port 8001` |

---

## ÌøÜ Success Criteria

By the end of this workshop you should have:
- ‚úÖ All CRUD functions implemented in `src/crud.py`
- ‚úÖ All API endpoints working in `src/main.py`
- ‚úÖ Tests passing in `tests/test_api.py`
- ‚úÖ Found and fixed the intentional bug
- ‚úÖ (Bonus) Azure OpenAI summarization working

**Stuck?** Check the `solution/` directory for reference implementations.
