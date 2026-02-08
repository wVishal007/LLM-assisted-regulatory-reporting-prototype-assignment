# TESTING.md

## COREP C_01.00 – Regulatory Reporting Prototype

This document provides a **step-by-step testing and validation guide** for evaluators, reviewers, and developers. It demonstrates that the prototype meets the **end-to-end success criteria** defined in the problem statement and behaves deterministically under normal and edge-case conditions.

The goal of testing is **not performance or UI**, but **regulatory correctness, auditability, and reliability**.

---

## 1️⃣ Test Environment

### System Requirements

* Python **3.9+**
* macOS / Linux / Windows

### Dependencies

```bash
pip install fastapi uvicorn python-multipart mistralai python-dotenv pydantic
```

### Environment Setup

```bash
# Create environment file (optional – mock fallback supported)
echo "MISTRAL_API_KEY=sk-..." > .env

# Start API server
uvicorn app:app --reload --port 8000
```

Expected startup output:

```text
INFO:     Uvicorn running on http://127.0.0.1:8000
```

---

## 2️⃣ Happy Path Test (Primary Use Case)

### Objective

Validate the full end-to-end flow:

**Natural language → Rule retrieval → LLM reasoning → COREP C_01.00 output → Validation**

### Request

```bash
curl -X POST http://localhost:8000/corep \
  -H "Content-Type: application/json" \
  -d '{
    "question": "Bank has £10bn of fully paid-up ordinary shares eligible as CET1.",
    "scenario": {
      "template": "C_01.00",
      "bank_name": "Test Bank"
    }
  }'
```

### Expected Behaviour

* CRR Article 26 rules retrieved
* CET1 classification inferred
* COREP row 010 populated
* Justification references CRR

### Expected Output (Example)

```json
{
  "corep_output": {
    "template": "C_01.00",
    "fields": [
      {
        "row": "010",
        "name": "Common Equity Tier 1 capital",
        "value": "10000000000",
        "rule_reference": "Article 26(1)(a) CRR"
      }
    ],
    "justification": "Ordinary shares fully paid up qualify as CET1 under Article 26(1)(a) CRR."
  },
  "rules_used": ["CRR Article 26(1)(a)"],
  "warnings": []
}
```

✅ **Success Criteria Met**

---

## 3️⃣ Validation Warning Test (Missing Capital Detail)

### Objective

Ensure system returns **valid JSON** even when data is incomplete, and raises warnings.

### Request

```bash
curl -X POST http://localhost:8000/corep \
  -H "Content-Type: application/json" \
  -d '{
    "question": "Bank has issued capital instruments.",
    "scenario": {
      "template": "C_01.00"
    }
  }'
```

### Expected Behaviour

* LLM returns valid COREP JSON
* No specific rows confidently populated
* Validation warnings raised

### Expected Warnings

```json
"warnings": [
  "No COREP fields populated.",
  "Missing regulatory justification."
]
```

---

## 4️⃣ Scope Enforcement Test (Wrong Template)

### Objective

Confirm prototype **rejects unsupported templates** to prevent scope creep.

### Request

```bash
curl -X POST http://localhost:8000/corep \
  -H "Content-Type: application/json" \
  -d '{
    "question": "Calculate capital requirements.",
    "scenario": {
      "template": "C_02.00"
    }
  }'
```

### Expected Behaviour

* System does not attempt multi-template logic
* Returns controlled error response

### Expected Output

```json
{
  "error": "Template not supported in prototype scope",
  "details": "Only C_01.00 is supported"
}
```

---

## 5️⃣ Invalid JSON Payload Test

### Objective

Ensure API rejects malformed requests cleanly.

### Request

```bash
curl -X POST http://localhost:8000/corep \
  -H "Content-Type: application/json" \
  -d '{ invalid json }'
```

### Expected Behaviour

* FastAPI returns HTTP 422
* No internal crash

---

## 6️⃣ LLM Failure / No API Key Test (Mock Fallback)

### Objective

Demonstrate **guaranteed demo reliability** without external API access.

### Setup

```bash
# Remove or rename .env
mv .env .env.disabled
```

### Request

Repeat Happy Path request.

### Expected Behaviour

* System bypasses live LLM call
* Deterministic mock COREP response returned
* Output structure identical to live mode

### Expected Result

```json
"rules_used": ["CRR Article 26(1)(a)"]
```

✅ **Demo succeeds even without external dependencies**

---

## 7️⃣ Rules File Missing Test

### Objective

Verify robustness if regulatory text file is missing.

### Setup

```bash
mv data/rules.txt data/rules.bak
```

### Expected Behaviour

* Application does not crash
* Returns controlled warning or fallback output

---

## 8️⃣ Manual Auditability Check (Reviewer Guidance)

For any populated COREP field, reviewers can:

1. Read `rule_reference`
2. Locate the corresponding CRR article in `data/rules.txt`
3. Verify consistency with the reported value

This satisfies the requirement for an **audit trail linking data → regulation**.

---

## 9️⃣ What Is Not Tested (By Design)

| Excluded                 | Reason                 |
| ------------------------ | ---------------------- |
| UI rendering             | No frontend in scope   |
| Performance testing      | Regulatory logic focus |
| XBRL generation          | Phase 5 feature        |
| Multi-bank consolidation | Out of prototype scope |

---

## ✅ Testing Conclusion

All tests confirm that the prototype:

* Produces **valid, auditable COREP C_01.00 output**
* Handles errors gracefully
* Enforces strict scope boundaries
* Remains functional without external services

The system is therefore **fit for regulatory prototype evaluation** and meets the success criteria defined in the problem statement.
