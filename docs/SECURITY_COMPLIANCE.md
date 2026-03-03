# ��� Security & Compliance Guide

Security patterns and compliance considerations for government applications.

---

## Overview

This guide covers secure coding practices relevant to:
- **FedRAMP** (Federal Risk and Authorization Management Program)
- **CJIS** (Criminal Justice Information Services) Security Policy
- **NIST 800-53** Security Controls

These patterns are demonstrated throughout the workshop codebase.

---

## 1. Input Validation & Sanitization

### XSS Prevention (Implemented in `models.py`)

```python
@field_validator("title", "description")
@classmethod
def sanitize_input(cls, v: str) -> str:
    """Strip HTML/script tags to prevent XSS."""
    cleaned = re.sub(r"<[^>]*>", "", v)
    cleaned = re.sub(r"javascript:", "", cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r"on\w+\s*=", "", cleaned, flags=re.IGNORECASE)
    return cleaned.strip()
```

**Why it matters**: Government portals are high-value targets. XSS can lead to session hijacking, data exfiltration, and credential theft.

### SQL Injection Prevention (Required in `crud.py`)

Always use parameterized queries:
```python
# ✅ CORRECT — parameterized
conn.execute("SELECT * FROM requests WHERE id = ?", (request_id,))

# ❌ WRONG — string interpolation (SQL injection risk!)
conn.execute(f"SELECT * FROM requests WHERE id = {request_id}")
```

**CJIS Requirement**: Section 5.10.1.1 — "Applications shall employ parameterized queries or stored procedures to prevent SQL injection attacks."

---

## 2. Authentication & Authorization

### JWT Patterns (Stubs in `security.py`)

Production requirements:
- Use **RS256** (asymmetric) for token signing in distributed systems
- Store signing keys in **Azure Key Vault**, not environment variables
- Implement token **refresh** and **revocation** mechanisms
- Set short expiration times (15-30 minutes for access tokens)
- Validate all claims (issuer, audience, expiration)

```python
# Production pattern (not workshop stub):
from azure.identity import DefaultAzureCredential
from azure.keyvault.secrets import SecretClient

credential = DefaultAzureCredential()
client = SecretClient(vault_url="https://your-vault.vault.azure.net/", credential=credential)
secret_key = client.get_secret("jwt-signing-key").value
```

**FedRAMP Control**: IA-5 — Authenticator Management

---

## 3. Secrets Management

### Rules
1. **Never** commit secrets to source control
2. Use `.env` files for local development only (`.gitignore` must exclude `.env`)
3. In production, use **Azure Key Vault** or equivalent
4. Rotate secrets on a defined schedule (90 days minimum)

### Environment Variables Pattern
```bash
# .env.sample (committed) — template only
AZURE_OPENAI_KEY=your-api-key-here

# .env (NOT committed) — actual secret
AZURE_OPENAI_KEY=sk-abc123...
```

**FedRAMP Control**: SC-28 — Protection of Information at Rest

---

## 4. Data Classification

For government service requests, consider:

| Data Element | Classification | Handling |
|-------------|---------------|----------|
| citizen_name | PII | Encrypt at rest, log access |
| citizen_email | PII | Encrypt at rest, limit retention |
| phone | PII | Encrypt at rest, mask in logs |
| address | PII / Location | Encrypt at rest, access controls |
| title, description | Public | May contain PII — scan and redact |
| status, category | Public | No special handling |

**CJIS Requirement**: Section 5.8 — "CJI shall be protected at rest and in transit."

---

## 5. Logging & Audit

### What to Log
- All authentication attempts (success and failure)
- Data access events (who accessed what, when)
- Data modification events (create, update, delete)
- Administrative actions
- Error conditions

### What NOT to Log
- Passwords or tokens
- Full PII (use masked values)
- Full credit card numbers
- Session cookies

```python
# ✅ Good logging
logger.info(f"Request {request_id} created by user {user_id}")
logger.warning(f"Failed auth attempt from IP {client_ip}")

# ❌ Bad logging
logger.info(f"User logged in with password {password}")
logger.info(f"Request created for {citizen_email} at {citizen_address}")
```

**FedRAMP Control**: AU-2 — Audit Events, AU-3 — Content of Audit Records

---

## 6. Rate Limiting

Demonstrated in `security.py` with the `RateLimiter` class:

- Prevents denial-of-service attacks
- Limits API abuse
- Required for public-facing government APIs

Production recommendations:
- Use **Azure API Management** for enterprise rate limiting
- Implement per-user and per-IP limits
- Return `429 Too Many Requests` with `Retry-After` header

---

## 7. HTTPS / Transport Security

- **Always** use HTTPS in production
- Configure TLS 1.2+ (disable TLS 1.0, 1.1)
- Use HSTS headers
- In Azure: use App Service managed certificates or Azure Front Door

**CJIS Requirement**: Section 5.10.1.2 — "Data in transit shall be encrypted using TLS 1.2 or higher."

---

## 8. Copilot Security Considerations

When using AI code generation tools in government contexts:

1. **Review all generated code** — AI can suggest insecure patterns
2. **Check for hardcoded secrets** — Copilot may generate placeholder credentials
3. **Validate SQL queries** — Ensure parameterization, not string formatting
4. **Scan dependencies** — Use `pip audit` or Dependabot for vulnerability scanning
5. **Code stays local** — Copilot processes code in the cloud; understand your data classification policies
6. **Audit trail** — Document which code was AI-assisted for compliance

---

## References

- [NIST 800-53 Rev 5](https://csf.tools/reference/nist-sp-800-53/r5/)
- [FedRAMP Authorization](https://www.fedramp.gov/)
- [CJIS Security Policy](https://www.fbi.gov/services/cjis/cjis-security-policy-resource-center)
- [OWASP Top 10](https://owasp.org/www-project-top-ten/)
- [GitHub Copilot Trust Center](https://resources.github.com/copilot-trust-center/)
