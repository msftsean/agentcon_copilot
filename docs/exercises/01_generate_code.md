# Exercise 1: Generate Code from Comments ⏱️ 10 minutes

## Goal
Use GitHub Copilot to complete CRUD operations in `src/crud.py`.

---

## Instructions

### Step 1: Open the file
Open `src/crud.py` in VS Code. You'll see function stubs with docstrings and `# TODO` comments.

### Step 2: Implement `create_request()`

1. Place your cursor on the line after the `pass` statement (or replace `pass`)
2. Start typing a comment:
   ```python
   # Insert the service request into the database using a parameterized query
   ```
3. Copilot will suggest an implementation — review it, then press `Tab` to accept
4. If the suggestion doesn't look right, press `Alt + ]` to see alternative suggestions

**Expected behavior**: The function should:
- Open a database connection using `with get_db() as conn:`
- Execute an INSERT statement with parameterized values (`?` placeholders)
- Get the new ID via `cursor.lastrowid`
- Return the created record by querying it back

### Step 3: Implement `get_request_by_id()`

1. Replace `pass` with a comment:
   ```python
   # Query the database for a service request with the given ID
   ```
2. Accept Copilot's suggestion

**Expected behavior**: SELECT query with WHERE id = ?, return `.fetchone()`

### Step 4: Implement `get_all_requests()`

This is the most complex function. Try this comment:
```python
# Build a dynamic SQL query with optional WHERE clauses for status and category
# Use parameterized queries, add ORDER BY created_at DESC, then LIMIT and OFFSET
```

**Expected behavior**: Dynamic query building with conditions list and params list

### Step 5: Implement `delete_request()`

```python
# Delete the service request with the given ID and return True if a row was deleted
```

### Step 6: Implement `count_requests_by_status()`

```python
# Group service requests by status and count them, return as a dictionary
```

---

## Verify Your Work

Start the server and test:
```bash
uvicorn src.main:app --reload
```

Open http://localhost:8000/docs and try the endpoints.

> **Note**: The API endpoints in `main.py` also need to be completed.
> You can do that now, or wait for Exercise 2.

---

## Copilot Tips for This Exercise

| Tip | Details |
|-----|---------|
| **Context is king** | Copilot reads `models.py` and `database.py` — use the same variable names |
| **Be specific in comments** | "parameterized INSERT query" > "insert data" |
| **Review before accepting** | Check for SQL injection (no f-strings in queries!) |
| **Try alternatives** | `Alt + ]` cycles through different suggestions |

---

## Stuck?

Check `solution/crud.py` for the complete implementation.
