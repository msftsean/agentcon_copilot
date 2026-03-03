# Exercise 2: Refactor & Improve ⏱️ 15 minutes

## Goal
Use Copilot Chat to enhance code quality, add error handling, and improve security.

---

## Instructions

### Part A: Add Error Handling (5 min)

1. Open `src/crud.py`
2. Open Copilot Chat (`Ctrl + Shift + I`)
3. Select the `create_request()` function
4. Ask Copilot:

> "Add try/except error handling with proper logging to this function. Log the error and re-raise with a descriptive message."

5. Review the suggestion — does it:
   - Catch specific exceptions (not bare `except`)?
   - Log useful context (function name, parameters)?
   - Re-raise or return a meaningful error?
6. Apply to other CRUD functions

### Part B: Enhanced Input Validation (5 min)

1. Open `src/models.py`
2. Ask Copilot Chat:

> "Add a validator that checks if the email domain is from a disposable email service. Reference the DISPOSABLE_DOMAINS set in security.py."

3. Or try inline chat (`Ctrl + I`) inside the model class:

> "Add a field validator for citizen_email that rejects disposable email domains"

4. Also try:

> "Add a validator that ensures the title doesn't contain only numbers or special characters"

### Part C: Documentation (3 min)

1. Select a function in `crud.py`
2. Ask Copilot:

> "Generate a comprehensive Google-style docstring for this function including Args, Returns, Raises, and Example sections"

3. Apply to 2-3 functions

### Part D: Query Optimization (2 min)

1. Look at `get_all_requests()` in `crud.py`
2. Ask Copilot Chat:

> "How can I optimize this database query for better performance? Consider adding indexes and query plan analysis."

3. Review the suggestions — Copilot should mention:
   - The indexes already created in `database.py`
   - Query plan with `EXPLAIN QUERY PLAN`
   - Avoiding `SELECT *` if only specific columns needed

---

## Example Prompts to Try

```
"Add try/except blocks with proper logging"
"Validate email domain is not disposable"
"Add comprehensive docstring in Google style"
"Optimize this query for performance"
"Add type hints to improve code clarity"
"Check this function for security vulnerabilities"
"Refactor this to reduce code duplication"
```

---

## Success Criteria

- ✅ Functions handle database errors gracefully (no unhandled exceptions crash the app)
- ✅ Input validation prevents bad data (disposable emails, XSS)
- ✅ Code has clear documentation
- ✅ Security best practices applied (parameterized queries, input sanitization)

---

## Discussion Points

- **When to trust Copilot's refactoring**: Always diff the changes!
- **Over-engineering**: Copilot may suggest more complexity than needed
- **Security review**: AI-generated code needs the same security review as human code
- **Test after refactoring**: Changes can introduce bugs — run `pytest` after each change

---

## Stuck?

Check `solution/crud.py` and `solution/main.py` for examples with full error handling.
