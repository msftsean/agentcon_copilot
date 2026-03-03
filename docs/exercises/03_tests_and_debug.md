# Exercise 3: Tests & Debugging ⏱️ 15 minutes

## Goal
Write comprehensive tests and find/fix an intentional bug using Copilot.

---

## Instructions

### Step 1: Understand the Test Setup (2 min)

Open `tests/test_api.py`. Notice:
- **Fixtures**: `client` (TestClient), `sample_request` (valid data), `setup_test_db` (fresh DB per test)
- **`test_health_check`**: Already complete — use as a pattern
- **Test stubs**: 7 functions with `pass` — you'll complete these

### Step 2: Complete the Test Stubs (8 min)

For each stub, place your cursor inside the function and let Copilot generate the test based on the docstring.

#### `test_create_request_success`
```python
# Create a request via POST /requests and verify:
# - Status code is 201
# - Response contains an id
# - Status defaults to "pending"
# - Title matches what we sent
```

#### `test_create_request_invalid_email`
```python
# Modify sample_request email to "not-valid" and POST
# Verify 422 validation error is returned
```

#### `test_create_request_xss_attempt`
```python
# Set title to '<script>alert("xss")</script>Pothole Report'
# POST the request
# Verify the response title does NOT contain '<script>'
```

#### `test_get_request_by_id`
```python
# POST to create a request, capture the id
# GET /requests/{id} and verify data matches
```

#### `test_get_nonexistent_request`
```python
# GET /requests/99999
# Verify 404 status code
```

#### `test_update_request_status`
```python
# POST to create a request
# PATCH /requests/{id}/status with {"status": "in_progress"}
# Verify status changed AND updated_at is not None
```

#### `test_delete_request`
```python
# POST to create, DELETE it, then GET to verify 404
```

### Step 3: Run the Tests (2 min)

```bash
pytest tests/ -v
```

### Step 4: Find the Bug! ��� (3 min)

When you run the tests, `test_update_request_status` should **fail** (if you wrote the assertion correctly).

**The assertion that catches it:**
```python
assert data["updated_at"] is not None, "BUG: updated_at should be set when status changes"
```

**What's wrong?**
Open `src/crud.py` and look at `update_request_status()`. The function updates the status but **never sets `updated_at`** to the current timestamp.

**How to fix it:**
1. Paste the error message into Copilot Chat
2. Ask: "Why is `updated_at` None after updating the status?"
3. Copilot will identify the missing timestamp update
4. Fix the SQL to include `updated_at = datetime.now().isoformat()`
5. Also: If status is "resolved", set `resolved_at` too!

**Before (buggy):**
```python
conn.execute(
    "UPDATE service_requests SET status = ? WHERE id = ?",
    (status_update.status.value, request_id),
)
```

**After (fixed):**
```python
now = datetime.now().isoformat()
conn.execute(
    "UPDATE service_requests SET status = ?, updated_at = ? WHERE id = ?",
    (status_update.status.value, now, request_id),
)
```

### Step 5: Re-run Tests

```bash
pytest tests/ -v
```

All tests should now pass! ✅

---

## Bonus: Add Edge Case Tests

If you finish early, ask Copilot to generate tests for:
- Empty title / description (should fail validation)
- Very long strings (> max_length)
- Invalid status values
- Pagination with skip and limit
- Filtering by category

---

## Success Criteria

- ✅ All 7 test stubs implemented
- ✅ Bug found and fixed in `update_request_status()`
- ✅ All tests pass with `pytest tests/ -v`
- ✅ XSS test validates security

---

## Stuck?

Check `solution/test_api.py` for the complete test suite.
