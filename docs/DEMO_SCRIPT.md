# 🎬 Demo Script & Live Runbook — AgentCon NYC Copilot Workshop

> **Your minute-by-minute script** for delivering the workshop.
> Every word to say, every file to click, every command to run.

---

## 📐 Architecture at a Glance

Show this diagram during the intro to orient participants:

```
┌─────────────────────────────────────────────────────────────────────┐
│                     🌐  BROWSER  (Swagger UI /docs)                │
└──────────────────────────────┬──────────────────────────────────────┘
                               │ HTTP
                               ▼
┌──────────────────────────────────────────────────────────────────────┐
│  🚀 FastAPI App (main.py)                                           │
│  ┌──────────┐  ┌──────────────┐  ┌───────────┐  ┌──────────────┐  │
│  │ Routing  │→ │  Pydantic    │→ │ CRUD Ops  │→ │   SQLite DB  │  │
│  │ main.py  │  │  models.py   │  │ crud.py   │  │  database.py │  │
│  │ ✏️ STUB  │  │ ✅ COMPLETE  │  │ ✏️ STUB   │  │ ✅ COMPLETE  │  │
│  └──────────┘  └──────┬───────┘  └───────────┘  └──────────────┘  │
│                        │                                            │
│                 ┌──────┴───────┐                                    │
│                 │  XSS Filter  │                                    │
│                 │ security.py  │                                    │
│                 │ ✅ COMPLETE  │                                    │
│                 └──────────────┘                                    │
└──────────────────────────────────────────────────────────────────────┘

 ✏️ STUB  = Participants complete these with Copilot
 ✅ COMPLETE = Already implemented, provides context for Copilot
```

### Exercise Flow

```
 Exercise 1          Exercise 2         Exercise 3          Exercise 4
 ──────────          ──────────         ──────────          ──────────
 🔨 Generate         🔧 Refactor        🧪 Test &           🤖 Azure
 CRUD code           & Improve          Debug Bug            OpenAI
     │                   │                  │                    │
     ▼                   ▼                  ▼                    ▼
 ┌─────────┐      ┌───────────┐      ┌──────────┐       ┌───────────┐
 │ crud.py │  →   │ crud.py   │  →   │test_api.py│  →   │azure_ai.py│
 │ main.py │      │ main.py   │      │ crud.py   │      │ main.py   │
 └─────────┘      └───────────┘      └──────────┘       └───────────┘
  10 min            15 min             15 min              10 min
```

---

## ⏱️ Timeline Overview

| Time | Phase | Your Energy |
|------|-------|-------------|
| 0:00–0:05 | 👋 Welcome & Setup | High energy, build excitement |
| 0:05–0:15 | 🔨 Exercise 1: Generate Code | Live demo → hands-on |
| 0:15–0:30 | 🔧 Exercise 2: Refactor & Improve | Copilot Chat demo → practice |
| 0:30–0:45 | 🧪 Exercise 3: Tests & Bug Hunt | Discovery moment → aha! |
| 0:45–0:55 | 🤖 Exercise 4: Azure OpenAI | Bonus / fast movers |
| 0:55–1:00 | 🎯 Wrap-up & Q&A | Key takeaways |

---

## 🔑 Pre-Show Checklist (T-15 minutes)

```
□ Codespace template launches and loads in < 3 minutes
□ Font size ≥ 16pt in VS Code (Ctrl/Cmd + =)
□ solution/ directory open in a SEPARATE window (not screen-shared)
□ Terminal clear, no leftover .db files
□ Swagger UI loads at http://localhost:8000/docs
□ Copilot active (check status bar icon — spinning = working)
□ This script open on your second screen / tablet
□ Water bottle nearby 💧
```

---

---

## 👋 ACT 1: Welcome & Setup (0:00–0:05)

---

### 🎤 WHAT TO SAY

> "Welcome to the GitHub Copilot Workshop! I'm [your name], and today
> we're going to build something real — a **city service request tracker**.
> Think NYC 311: citizens report potholes, broken streetlights, park
> damage, and city crews fix them."

*(pause — let it land)*

> "Here's the twist: the code is **intentionally incomplete**.
> Your job is to use GitHub Copilot to finish it. And there's a
> **hidden bug** that you'll need to find. 🐛"

*(smile — get them curious)*

> "Everything runs in GitHub Codespaces — no installs, no accounts,
> just click the green button."

### 💻 WHAT TO DO

1. **Share the repo link** in chat / slide
2. Say: *"Click 'Open in Codespace' now — it takes about 2 minutes to spin up."*
3. While Codespaces boot, show the architecture diagram above
4. Quick poll: *"Raise your hand if you've used Copilot before."* (gauge the room)
5. *"Great — whether you have or haven't, you'll learn new techniques today."*

### 📂 WHAT TO SHOW

Open the file explorer and walk through the structure (30 seconds max):

```
📁 src/
  📄 main.py        ← "Your API endpoints — mostly empty stubs"
  📄 crud.py        ← "Database operations — the TODO functions"
  📄 models.py      ← "Already done — Pydantic models with XSS protection"
  📄 database.py    ← "Already done — SQLite setup"
  📄 security.py    ← "Already done — security patterns for discussion"

📁 tests/
  📄 test_api.py    ← "Your test suite — stubs to complete"

📁 solution/        ← "Cheat code if you get stuck 😉"

📁 evals/           ← "Automated grading — run to check your progress"
```

### ⏰ TIME CHECK: Move to Exercise 1 at 0:05 sharp

---

---

## 🔨 ACT 2: Exercise 1 — Generate Code (0:05–0:15)

---

### 🎤 WHAT TO SAY

> "Alright, let's write some code. Open \`src/crud.py\`."

*(wait 10 seconds for people to find it)*

> "You'll see six functions with docstrings and \`pass\` bodies.
> Copilot reads those docstrings as context — the better they are,
> the better the suggestions."

### 💻 LIVE DEMO: \`create_request()\` (3 minutes)

**Step by step — narrate everything you do:**

1. **Open** \`src/crud.py\`

2. **Scroll** to \`create_request()\` — point out the docstring

3. **Say:**
   > "I'm going to delete \`pass\` and write a comment. Watch what Copilot does."

4. **Type this comment** (slowly, let audience read):
   \`\`\`python
   # Insert the service request into the database using a parameterized query
   \`\`\`

5. **Wait** for Copilot's ghost text to appear

6. **Say:**
   > "Look at that — Copilot read the \`ServiceRequestCreate\` model from
   > \`models.py\` and the \`get_db()\` context manager from \`database.py\`.
   > It knows the column names, it's using \`?\` placeholders for SQL
   > injection prevention. That's not magic — it's context."

7. **Press Tab** to accept

8. **Say:**
   > "But here's the critical part — **always review**. Let me check:
   > - ✅ Uses \`with get_db()\` context manager
   > - ✅ Parameterized query — no string formatting
   > - ✅ Returns the created record with its new ID
   > That looks good. Let's move on."

### 🙌 HAND OFF TO PARTICIPANTS (7 minutes)

> "Your turn! Complete the remaining functions:
> - \`get_request_by_id()\`
> - \`get_all_requests()\` — this one's the trickiest, needs dynamic WHERE clauses
> - \`delete_request()\`
> - \`count_requests_by_status()\`
>
> Write descriptive comments and let Copilot suggest. Tab to accept,
> Alt+] to see alternatives."

**Walk the room / watch chat.** Common issues:

| 🚨 Problem | 💡 Fix |
|-------------|--------|
| Copilot not suggesting | "Delete \`pass\`, add a comment, press Enter, wait 2 sec" |
| Wrong SQL column names | "Check \`database.py\` for the schema" |
| \`get_all_requests\` too complex | "Break it up: first build conditions, then build query" |
| Someone finishes early | "Try running \`uvicorn src.main:app --reload\` and hit /docs" |

### ⏰ TIME CALLS

- **0:12** → *"3 minutes left — if you're stuck, peek at \`solution/crud.py\`"*
- **0:15** → *"Let's move on — you can keep working, but I'm going to show Exercise 2"*

---

---

## 🔧 ACT 3: Exercise 2 — Refactor & Improve (0:15–0:30)

---

### 🎤 WHAT TO SAY

> "You've seen Copilot generate code from comments. Now let's use
> **Copilot Chat** for a conversation. This is where it gets powerful."

### 💻 LIVE DEMO: Copilot Chat (5 minutes)

**Demo 1 — Error Handling:**

1. **Open Copilot Chat** — \`Ctrl + Shift + I\` (or Cmd on Mac)

2. **Select** the \`create_request()\` function body

3. **Type in chat:**
   \`\`\`
   Add try/except error handling with logging to this function.
   Log the error and re-raise HTTPException with a 500 status code.
   \`\`\`

4. **Say while waiting:**
   > "Notice I'm being specific — I told it what to catch, what to log,
   > what to return. Vague prompts get vague answers."

5. **Review the diff** — point out changes before accepting

6. **Say:**
   > "See how it imported \`logging\` at the top? Copilot understands
   > the full file, not just the selection."

**Demo 2 — Inline Chat:**

1. **Put cursor** inside \`get_all_requests()\`
2. **Press** \`Ctrl + I\` (inline chat)
3. **Type:** \`Add a Google-style docstring with Args, Returns, and Raises\`
4. **Accept** the suggestion
5. **Say:**
   > "Inline chat for quick tweaks, full chat for bigger conversations."

**Demo 3 — Security Review:**

1. **Say:**
   > "Here's a pro move. Select your entire \`crud.py\` and ask:"

2. **Type in chat:**
   \`\`\`
   Review this code for SQL injection vulnerabilities and security issues.
   Are all queries properly parameterized?
   \`\`\`

3. **Say:**
   > "This is how you use Copilot as a code reviewer. In government
   > systems — FedRAMP, CJIS — this kind of review is mandatory."

### 🙌 HAND OFF TO PARTICIPANTS (10 minutes)

> "Now you try. Here are some prompts to experiment with:"

Write these on-screen or share in chat:

\`\`\`
🔹 "Add input validation to reject disposable email domains"
🔹 "Optimize get_all_requests for performance"
🔹 "Add comprehensive error handling to all CRUD functions"
🔹 "Generate type hints for all return values"
🔹 "Now complete the API endpoint stubs in src/main.py"
\`\`\`

> "The key one is **main.py** — you need those endpoints working for
> Exercise 3. Ask Copilot Chat: 'Complete the POST /requests endpoint
> in main.py using the create_request function from crud.py'"

**Walk the room.** Key teaching moments to watch for:

| 🎯 Moment | 💬 What to Say |
|-----------|---------------|
| Someone accepts without reviewing | "Always read the diff first — Copilot is confident, not always correct" |
| Copilot hallucinates an import | "Great catch! This is why review matters. Remove that." |
| Someone asks great prompt | "Excellent prompt — notice how specific that was?" |

### ⏰ TIME CALLS

- **0:25** → *"5 minutes — make sure your main.py endpoints are working!"*
- **0:28** → *"Verify: run \`uvicorn src.main:app --reload\` and POST a request at /docs"*
- **0:30** → *"Moving to tests — this is where we find the bug 🐛"*

---

---

## 🧪 ACT 4: Exercise 3 — Tests & Bug Hunt (0:30–0:45)

---

### 🎤 WHAT TO SAY

> "Code without tests is just a suggestion. Let's write tests —
> and in the process, we'll discover a sneaky bug."

### 💻 SETUP DEMO (2 minutes)

1. **Open** \`tests/test_api.py\`

2. **Point out:**
   > "The fixture creates a fresh temp database for every test —
   > no test pollution. And \`client\` gives us a FastAPI test client."

3. **Run:**
   \`\`\`bash
   pytest tests/test_api.py -v
   \`\`\`

4. **Say:**
   > "See? \`test_health_check\` passes, the rest are stubs with \`pass\`.
   > Let's fix that."

### 💻 LIVE DEMO: Write a Test (3 minutes)

1. **Go to** \`test_create_request_success\`

2. **Delete** \`pass\` and type:
   \`\`\`python
   # POST a valid request and verify 201 status with correct data
   \`\`\`

3. **Let Copilot generate** — it should produce something like:
   \`\`\`python
   response = client.post("/requests", json=sample_request)
   assert response.status_code == 201
   data = response.json()
   assert data["title"] == sample_request["title"]
   assert data["status"] == "pending"
   assert data["id"] is not None
   \`\`\`

4. **Run the single test:**
   \`\`\`bash
   pytest tests/test_api.py::test_create_request_success -v
   \`\`\`

5. **If it passes:**
   > "Green! Copilot wrote a passing test from a one-line comment."

   **If it fails (because main.py stubs not complete):**
   > "Red — because the endpoint isn't wired up yet.
   > That's what tests do — they show you what's missing."

### 🙌 HAND OFF: Complete More Tests (5 minutes)

> "Complete as many test stubs as you can. Use Copilot for each one.
> The most important one is \`test_update_request_status\` — that's
> where the bug lives."

### 🐛 THE BUG HUNT (5 minutes) ⭐ KEY WORKSHOP MOMENT

**When someone runs \`test_update_request_status\` and it fails:**

1. **Show the failure:**
   \`\`\`
   AssertionError: BUG: updated_at should be set when status changes
   assert None is not None
   \`\`\`

2. **Say:**
   > "There it is! 🐛 When we update the status of a request,
   > \`updated_at\` stays \`None\`. Something is missing in the CRUD layer."

3. **Demo debugging with Copilot Chat:**

   Open chat and type:
   \`\`\`
   The test_update_request_status test fails because updated_at is None
   after calling update_request_status(). Look at the function in crud.py
   and tell me what's wrong.
   \`\`\`

4. **Copilot should respond** with something like:
   > "The \`update_request_status\` function updates the status but never
   > sets \`updated_at\`. Add \`updated_at = datetime.now().isoformat()\` to
   > the UPDATE query."

5. **Fix it live:**
   \`\`\`python
   now = datetime.now().isoformat()
   conn.execute(
       "UPDATE service_requests SET status = ?, updated_at = ? WHERE id = ?",
       (status_update.status.value, now, request_id),
   )
   \`\`\`

6. **Run the test again — green!** 🎉

7. **Say:**
   > "This is the workflow: write tests → find bugs → use Copilot to
   > debug → fix → confirm. Whether the code was written by you,
   > Copilot, or a teammate — tests are how you verify correctness."

### 🔒 SECURITY DISCUSSION (2 minutes)

> "One more thing — look at \`test_create_request_xss_attempt\`.
> We're injecting \`<script>\` tags into the title. The Pydantic
> validator in \`models.py\` strips them out. In government systems
> — FedRAMP, CJIS — this isn't nice-to-have. It's **required**."

### ⏰ TIME CHECK: 0:45 — Move to Exercise 4

---

---

## 🤖 ACT 5: Exercise 4 — Azure OpenAI (0:45–0:55)

---

### 🎤 WHAT TO SAY

> "For those who finished Exercises 1-3 — this is the bridge from
> code completion to AI agents. We're going to add an endpoint
> that uses Azure OpenAI to summarize service requests."

> "If you're still working on earlier exercises, keep going —
> this one is bonus."

### 💻 QUICK DEMO (5 minutes)

1. **Say:**
   > "Let me use Copilot to scaffold the entire integration."

2. **Open Copilot Chat and type:**
   \`\`\`
   Create a new file src/azure_ai.py that:
   1. Imports the OpenAI SDK configured for Azure
   2. Reads AZURE_OPENAI_ENDPOINT and AZURE_OPENAI_KEY from environment
   3. Has a function summarize_requests(requests: list[dict]) -> str
      that sends the requests to GPT-4 and asks for a structured summary
      with categories, priority distribution, and recommended actions
   \`\`\`

3. **Review the generated file** — point out:
   - Environment variable usage (not hardcoded keys)
   - Structured prompt engineering
   - Error handling

4. **Say:**
   > "Same pattern you'd use for building agents, RAG, or any
   > LLM-powered feature. The Copilot skills you learned today
   > — comments, chat, review — they all apply to AI engineering."

### 🙌 HAND OFF (5 minutes)

> "Wire up a \`POST /summarize\` endpoint in \`main.py\`.
> If you don't have Azure credentials, mock the response —
> the pattern is what matters."

---

---

## 🎯 ACT 6: Wrap-up & Q&A (0:55–1:00)

---

### 🎤 CLOSING SCRIPT

> "Let's recap what you accomplished in 60 minutes:"

Show this on screen:

\`\`\`
✅ Generated CRUD operations from comments          → Exercise 1
✅ Refactored with Copilot Chat                     → Exercise 2
✅ Wrote tests and found a real bug                  → Exercise 3
✅ Integrated AI (Azure OpenAI)                      → Exercise 4

🧠 KEY LESSONS:
   1. Copilot accelerates — but YOU are the pilot
   2. Context is everything — good comments = great suggestions
   3. Always review generated code (especially SQL and auth)
   4. Tests catch bugs in ALL code — human or AI-generated
   5. These skills scale from code gen → agents → production AI
\`\`\`

> "One command to see how you did:"

\`\`\`bash
pytest evals/eval_exercises.py -v --tb=short
\`\`\`

> "Green on everything? You nailed it. Red on the bug tests?
> That means you still have the starter bug — check the solution
> in \`solution/crud.py\`."

### 📊 EVAL SCOREBOARD

If you want a dramatic finish, show the eval summary:

\`\`\`
📊 EVALUATION RESULTS
─────────────────────────────────────
 Exercise 1a (create)        ✅ / ❌
 Exercise 1b (get by id)     ✅ / ❌
 Exercise 1c (list/filter)   ✅ / ❌
 Exercise 1d (delete)        ✅ / ❌
 Exercise 2  (endpoints)     ✅ / ❌
 Exercise 3  (bug fix)       ✅ / ❌
 Exercise 4  (security)      ✅ / ❌
 Full lifecycle              ✅ / ❌
─────────────────────────────────────
\`\`\`

### 📚 RESOURCES TO SHARE

> "This repo stays up — clone it, fork it, use it to teach your teams."

- 📖 GitHub Copilot Docs: \`docs.github.com/copilot\`
- 🤖 Azure OpenAI Docs: \`learn.microsoft.com/azure/ai-services/openai\`
- 🏗️ This repo: *(share link)*
- 📋 Feedback survey: *(share link)*

### ❓ Q&A (remaining time)

> "Questions? Anything about Copilot, the code, security patterns,
> or how this applies to your projects?"

---

---

## 🚨 Emergency Playbook

| 🆘 Scenario | 🔧 Response |
|-------------|-------------|
| 🌐 WiFi dies | Switch to local dev; solution/ files work offline |
| 🤖 Copilot is down | Use solution/ files; focus on code review & testing |
| ⏰ Running behind | Skip Exercise 4; extend Exercise 3 to fill time |
| 🏃 Everyone finishes early | Deep-dive into \`security.py\`; discuss FedRAMP/CJIS patterns; run \`pytest evals/eval_security.py -v\` |
| 😕 Someone is lost on Ex 1 | Point to \`solution/crud.py\`; have them copy and understand |
| 💥 Import errors in Codespace | \`pip install -r requirements.txt\` and restart terminal |
| 🗄️ Database locked errors | \`rm -f *.db\` and restart the server |

---

## 📋 Quick-Reference Commands

\`\`\`bash
# 🚀 Start the server
uvicorn src.main:app --reload

# 🧪 Run all tests
pytest tests/ -v

# 📊 Run exercise evaluations
pytest evals/eval_exercises.py -v --tb=short

# 🔒 Run security evaluations
pytest evals/eval_security.py -v

# 🧹 Reset database
rm -f *.db && python -c "from src.database import init_db; init_db()"

# 📈 Test count summary
pytest tests/ evals/ --collect-only -q
\`\`\`

---

## 🧠 Presenter Notes

### Energy Management
- 🔥 **High energy** for intro and bug reveal — these are your story beats
- 🧘 **Calm energy** during hands-on — walk the room, answer questions quietly
- 🎉 **Celebratory** when tests go green — "Yes! That's the workflow!"

### Audience Reads
- **If they're fast**: Push Exercise 4, deeper security discussion
- **If they're slow**: Skip Exercise 4, extend hands-on time for Ex 1–3
- **If they're mixed**: Pair fast/slow participants together

### Things NOT to Say
- ❌ "This is easy" — it undermines people who are struggling
- ❌ "Copilot always gets it right" — it doesn't, and that's part of the lesson
- ❌ "Just copy from solution/" — defeats the purpose; guide them instead

### Things TO Say
- ✅ "What did Copilot suggest? Let's look at it together."
- ✅ "That's a great question — let's ask Copilot and see what it says."
- ✅ "The bug is intentional — don't feel bad if your code breaks."
