# Exercise 4 (BONUS): Azure OpenAI Integration ⏱️ 10-15 minutes

## Goal
Bridge from code generation to agentic AI by adding an Azure OpenAI-powered summarization endpoint.

---

## Prerequisites
- Exercises 1-3 completed
- Azure OpenAI resource with a GPT-4 deployment (or mock without one)

---

## Instructions

### Step 1: Configure Environment (2 min)

Copy `.env.sample` to `.env` and fill in your Azure OpenAI credentials:
```bash
cp .env.sample .env
```

Edit `.env`:
```
AZURE_OPENAI_ENDPOINT=https://your-resource.openai.azure.com/
AZURE_OPENAI_KEY=your-api-key-here
AZURE_OPENAI_DEPLOYMENT=gpt-4
AZURE_OPENAI_API_VERSION=2024-02-15-preview
```

> **No Azure OpenAI access?** Skip to the "Mock Mode" section below.

### Step 2: Create `src/azure_ai.py` (5 min)

Create a new file `src/azure_ai.py` and use Copilot to help you:

1. Start with these comments:
```python
"""
Azure OpenAI integration for service request summarization.
Uses the Azure OpenAI SDK to generate AI-powered summaries.
"""

# Import the Azure OpenAI client, os, and json
# Load environment variables from .env
# Initialize the AzureOpenAI client with endpoint, api_key, and api_version from env vars
```

2. Then add the summarization function:
```python
# Create a function called summarize_requests that takes a list of service request dicts
# Use the Azure OpenAI client to generate a summary
# The prompt should ask for: overall summary, request count, unique categories, and average priority
# Return structured JSON with summary, request_count, categories, and avg_priority
```

3. Let Copilot generate the implementation!

**Expected structure:**
```python
import json
import os
from openai import AzureOpenAI
from dotenv import load_dotenv

load_dotenv()

client = AzureOpenAI(
    azure_endpoint=os.getenv("AZURE_OPENAI_ENDPOINT"),
    api_key=os.getenv("AZURE_OPENAI_KEY"),
    api_version=os.getenv("AZURE_OPENAI_API_VERSION"),
)

DEPLOYMENT = os.getenv("AZURE_OPENAI_DEPLOYMENT", "gpt-4")


def summarize_requests(requests: list[dict]) -> dict:
    """Generate an AI-powered summary of service requests."""
    # Build a prompt with the request data
    prompt = f"""Analyze these {len(requests)} city service requests and provide:
1. A brief overall summary (2-3 sentences)
2. The total count
3. List of unique categories
4. The average priority level

Service requests:
{json.dumps(requests, indent=2)}

Respond in JSON format with keys: summary, request_count, categories, avg_priority"""

    response = client.chat.completions.create(
        model=DEPLOYMENT,
        messages=[
            {"role": "system", "content": "You are a city services analyst. Respond only with valid JSON."},
            {"role": "user", "content": prompt},
        ],
        temperature=0.3,
        max_tokens=500,
    )

    result = json.loads(response.choices[0].message.content)
    return result
```

### Step 3: Add the API Endpoint (3 min)

Add this to the bottom of `src/main.py` (before the bonus comment):

```python
# POST /summarize - Generate AI summary of service requests
# Accept a list of request IDs or use all requests
# Call summarize_requests() from azure_ai.py
# Return the AI-generated summary
```

Let Copilot generate the endpoint implementation.

### Step 4: Test It (2 min)

```bash
uvicorn src.main:app --reload
```

Go to http://localhost:8000/docs, find the `/summarize` endpoint, and try it.

**Expected response:**
```json
{
  "summary": "There are 3 service requests: 2 infrastructure issues (pothole, streetlight) and 1 park maintenance. All are pending review.",
  "request_count": 3,
  "categories": ["roads", "utilities", "parks"],
  "avg_priority": "medium"
}
```

---

## Mock Mode (No Azure Credentials)

If you don't have Azure OpenAI access, create a mock version:

```python
def summarize_requests(requests: list[dict]) -> dict:
    """Mock summarization for demo purposes."""
    categories = list(set(r.get("category", "other") for r in requests))
    priorities = [r.get("priority", "medium") for r in requests]

    return {
        "summary": f"There are {len(requests)} service requests across {len(categories)} categories. Most are pending review.",
        "request_count": len(requests),
        "categories": categories,
        "avg_priority": max(set(priorities), key=priorities.count),
    }
```

---

## Why This Matters

This exercise demonstrates the progression:

1. **GitHub Copilot** → Code-level AI assistance (Exercises 1-3)
2. **Azure OpenAI API** → AI as a service in your application (this exercise)
3. **Agentic AI** → Autonomous AI agents that use tools and make decisions (next step!)

The same patterns you used here — structured prompts, JSON output, error handling — are the foundation for building multi-agent systems.

---

## Success Criteria

- ✅ Azure OpenAI client initializes (or mock works)
- ✅ POST `/summarize` endpoint responds
- ✅ Returns structured JSON summary
- ✅ Handles errors gracefully (missing credentials, API failures)
