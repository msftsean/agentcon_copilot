# Ì≥ã Instructor Runbook ‚Äî AgentCon NYC Copilot Workshop

Minute-by-minute facilitation guide for the 60-minute workshop session.

---

## Pre-Workshop Checklist (15 min before)

- [ ] Verify Codespace template launches correctly
- [ ] Test all exercises end-to-end with solution code
- [ ] Prepare screen sharing with font size ‚â• 16pt
- [ ] Open `solution/` files as reference (hidden from screen share)
- [ ] Have backup WiFi / hotspot ready
- [ ] Prepare post-workshop survey link

---

## Ìµê 0:00‚Äì0:05 ‚Äî Welcome & Environment Setup

### Talking Points
- "We're building a **city service request tracker** ‚Äî think 311 for reporting potholes, streetlights, etc."
- "Everything runs locally in Codespaces ‚Äî no Azure account needed (until Exercise 4)"
- "The repo has **incomplete code** ‚Äî you'll use Copilot to finish it"

### Actions
1. Share the repository link
2. Have participants click "Open in Codespace"
3. While Codespaces launch, explain the project structure
4. Quick poll: "Who has used Copilot before?" (hand raise)

### Common Issues
- **Copilot not active**: Ensure participants have an active license
- **Codespace slow**: Give it 2-3 minutes; have them read the Participant Guide meanwhile

---

## Ìµê 0:05‚Äì0:15 ‚Äî Exercise 1: Generate Code (Live Demo + Hands-on)

### Live Demo (3 min)
1. Open `src/crud.py`
2. Show the function stubs with TODOs
3. **Demo `create_request()`**:
   - Place cursor after the docstring
   - Type: `# Insert the service request into the database using parameterized query`
   - Let Copilot generate the implementation
   - Walk through the suggestion before accepting
4. **Key teaching moment**: "Notice how Copilot read `models.py` and `database.py` ‚Äî it understands context!"

### Participant Hands-on (7 min)
- Tell participants: "Now you do the rest ‚Äî complete the remaining functions"
- Walk the room / monitor chat for questions
- Functions to complete: `get_request_by_id`, `get_all_requests`, `delete_request`, `count_requests_by_status`

### Time Check
- At 0:12, remind: "3 minutes left ‚Äî if stuck, check the `solution/crud.py` file"
- At 0:15, move on even if some haven't finished

---

## Ìµê 0:15‚Äì0:30 ‚Äî Exercise 2: Refactor & Improve

### Talking Points
- "Copilot is great for generating code, but **you are the pilot** ‚Äî always review"
- "Let's use Copilot Chat to improve what we've built"

### Guided Walkthrough (5 min)
1. Open Copilot Chat (`Ctrl + Shift + I`)
2. Demo prompt: "Add try/except error handling with logging to the create_request function in crud.py"
3. Show how to review the diff before accepting
4. Demo prompt: "Add a comprehensive Google-style docstring to this function"

### Participant Hands-on (10 min)
- Suggested prompts to try:
  - "Add input validation to check for disposable email domains"
  - "Optimize the get_all_requests query for performance"
  - "Add type hints and better error messages"
- Walk the room ‚Äî help participants who get off-track

### Teaching Moments
- **Hallucinations**: If Copilot generates incorrect code, use it as a teaching moment
- **Critical review**: Emphasize checking generated SQL for injection risks
- **Security**: Point to `security.py` for reference patterns

---

## Ìµê 0:30‚Äì0:45 ‚Äî Exercise 3: Tests & Debugging

### Setup (2 min)
1. "Now let's write tests and find a bug!"
2. Open `tests/test_api.py` ‚Äî show the fixture and health check test
3. Run: `pytest tests/ -v` ‚Äî show the health check passes

### Guided Demo (3 min)
1. Demo completing `test_create_request_success`:
   - Place cursor inside the function
   - Type a comment describing the test
   - Let Copilot generate the assertion
2. Run: `pytest tests/test_api.py::test_create_request_success -v`

### Participant Hands-on (7 min)
- Complete the remaining test stubs
- Run tests frequently: `pytest tests/ -v`

### Bug Hunt! (3 min)
- When `test_update_request_status` fails:
  - **The Bug**: `update_request_status()` in `crud.py` doesn't set `updated_at`
  - Ask participants to paste the error into Copilot Chat
  - Demo: "Why is updated_at None after calling update_request_status?"
  - Copilot should identify the missing `updated_at = datetime.now()` update
  - Fix it live

### Security Test Discussion
- Highlight `test_create_request_xss_attempt` ‚Äî explain why input sanitization matters
- Connect to FedRAMP/CJIS: "In government systems, this isn't optional"

---

## Ìµê 0:45‚Äì0:55 ‚Äî Exercise 4: Azure OpenAI (Bonus)

### Context (2 min)
- "This is the bridge from **code completion** to **AI agents**"
- "Same pattern you'd use for building agentic systems: LLM call + structured output"
- Only for participants who finished Exercises 1-3

### Quick Demo (3 min)
1. Create `src/azure_ai.py`
2. Use Copilot to generate Azure OpenAI client boilerplate
3. Show the prompt engineering pattern for structured summaries
4. Note: Requires Azure OpenAI credentials (demo with mock if needed)

### Hands-on (5 min)
- Participants work on their own
- Those without Azure credentials can mock the response
- Reference: `docs/exercises/04_bonus_azure_openai.md`

---

## Ìµê 0:55‚Äì1:00 ‚Äî Wrap-up & Q&A

### Key Takeaways (3 min)
1. **Copilot accelerates, but you steer** ‚Äî always review generated code
2. **Context matters** ‚Äî good comments and project structure = better suggestions
3. **Security is non-negotiable** ‚Äî validate inputs, parameterize queries, sanitize output
4. **Testing catches bugs** ‚Äî even (especially!) in AI-generated code
5. **From code gen to agents** ‚Äî same skills scale to agentic AI systems

### Resources to Share
- GitHub Copilot docs: https://docs.github.com/copilot
- Azure OpenAI docs: https://learn.microsoft.com/azure/ai-services/openai
- This repo: remains available after the workshop

### Q&A (2 min)
- Open floor for questions
- Share post-workshop survey link

---

## Ì¥ß Emergency Procedures

| Scenario | Response |
|----------|----------|
| WiFi goes down | Switch to local development; have USB drives with repo |
| Copilot service outage | Pivot to manual coding with solution files as guide |
| All participants finish early | Deep dive into security.py; discuss FedRAMP patterns |
| Participants stuck on Exercise 1 | Point to solution/crud.py; move to Exercise 2 |
| Azure OpenAI quota exceeded | Use mock responses; focus on the pattern, not the API |
