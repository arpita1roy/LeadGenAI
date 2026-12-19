# LeadGen AI — Agentic Lead Qualification & CRM

An AI-powered agentic CRM system that automates lead qualification, evaluates prospective customers, and supports controlled CRM operations through intelligent tool calling and human approval workflows.

## Overview

LeadGen AI uses Large Language Models (LLMs) and agent-based workflows to collect and analyze customer information, assign qualification scores, categorize leads, and manage lead records.

Built using **Python, LangGraph, FastAPI, and Groq**, the system combines automated decision-making with execution controls, tool permissions, observability, evaluation, and failure recovery.

## Key Features

- **AI-Powered Lead Qualification:** Extracts structured customer information and evaluates leads based on their requirements, budget, timeline, company, and email.
- **Automated Lead Scoring:** Assigns qualification scores from 0–100 and categorizes leads as Hot, Warm, or Cold.
- **Agent Execution Control:** Centralized LLM configuration, timeout handling, retry configuration, and execution limits.
- **Tool Permissions & Guardrails:** Controls access to CRM tools and validates permitted operations.
- **Human-in-the-Loop Approval:** Introduces approval checkpoints before sensitive CRM status updates.
- **Observability & Execution Tracing:** Records execution IDs, timestamps, execution duration, tool activity, and errors.
- **Evaluation Framework:** Uses predefined test cases to measure qualification performance.
- **Failure Recovery:** Preserves lead records when AI qualification fails and supports safe requalification.
- **Duplicate Prevention:** Prevents duplicate lead creation based on email addresses.

## Technology Stack

| Component | Technology |
|---|---|
| Programming Language | Python |
| Backend Framework | FastAPI |
| Agent Workflow | LangGraph |
| LLM Integration | Groq / ChatGroq |
| AI Model | openai/gpt-oss-20b |
| Database | SQLite |
| ORM | SQLAlchemy |
| API Testing | FastAPI TestClient |
| Test Framework | Pytest |
| Frontend | HTML, CSS, JavaScript |

## System Architecture

```text
                 User
                  |
                  v
          Frontend Interface
                  |
                  v
             FastAPI
                  |
                  v
          Lead Qualification
                  |
                  v
          LangGraph Agent
                  |
          +-------+-------+
          |               |
          v               v
       Groq LLM       Execution Control
          |               |
          +-------+-------+
                  |
                  v
          CRM Tool Layer
                  |
          +-------+-------+
          |               |
          v               v
     Tool Permissions  Human Approval
          |               |
          +-------+-------+
                  |
                  v
             SQLite DB
                  |
                  v
       Logging & Evaluation
```

## Lead Qualification Logic

The system evaluates leads using the following scoring criteria:

| Qualification Parameter | Score |
|---|---:|
| Requirements | 30 |
| Budget | 25 |
| Timeline | 25 |
| Company | 10 |
| Email | 10 |
| **Maximum Score** | **100** |

### Lead Categories

| Score | Category |
|---|---|
| 70–100 | Hot |
| 40–69 | Warm |
| 0–39 | Cold |

The qualification process extracts structured information and identifies missing details to support further lead conversations.

## Implementation Phases

### Phase 1 — Agent Execution Control & Resilience

- Centralized LLM initialization and configuration.
- Configured a 60-second timeout and retry policy.
- Introduced a maximum graph execution step limit of 5.
- Centralized agent execution and exception handling.
- Added execution logging.

### Phase 2 — Tool Permissions & Guardrails

- Implemented a centralized tool permission policy.
- Defined READ and WRITE permission levels.
- Restricted CRM read tools to explicitly permitted operations.
- Added CRM status validation.
- Introduced human approval requirements for sensitive actions.
- Implemented approval request, pending approval, and decision APIs.

### Phase 3 — Observability & Execution Tracing

- Generated unique execution IDs.
- Recorded agent function names and UTC timestamps.
- Measured execution duration.
- Added structured success and failure logs.
- Added CRM tool execution logging.
- Captured exceptions and tracebacks for debugging.

### Phase 4 — Evaluation Framework

- Created a fixed dataset of 5 lead qualification evaluation cases.
- Implemented automated qualification evaluation using the Groq model.
- Compared actual scores and categories against expected results.
- Recorded qualification execution times.
- Added automated API validation, permission, and execution failure tests.

**Evaluation results on the fixed test dataset:**

| Metric | Result |
|---|---:|
| Evaluation Cases | 5 |
| Passed Cases | 5 |
| Pass Rate | 100% |
| Average Execution Time | 1.34 seconds |

*Note: These results represent the fixed five-case evaluation dataset and are not a guarantee of performance on all real-world leads.*

### Phase 5 — Agent Reliability & Recovery

- Added qualification status tracking: Pending, Qualified, and Failed.
- Preserved lead records when AI qualification fails.
- Implemented safe lead requalification.
- Preserved previous qualification data when requalification fails.
- Added duplicate email detection.
- Implemented automated failure recovery tests.

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/leads` | Create and qualify a new lead |
| GET | `/api/leads` | Retrieve lead records |
| GET | `/api/leads/{lead_id}` | Retrieve a specific lead |
| PUT | `/api/leads/{lead_id}` | Update a lead |
| DELETE | `/api/leads/{lead_id}` | Delete a lead |
| POST | `/api/leads/{lead_id}/requalify` | Requalify an existing lead |
| POST | `/api/approvals/` | Create an approval request |
| GET | `/api/approvals/pending` | Retrieve pending approvals |
| POST | `/api/approvals/{approval_id}/decision` | Approve or reject a request |

Interactive API documentation is available through FastAPI Swagger UI.

## Project Structure

```text
LeadGenAI/
│
├── app/
│   ├── agent/
│   │   ├── qualifier.py
│   │   └── execution_controller.py
│   │
│   ├── models/
│   │   └── lead.py
│   │
│   ├── schemas/
│   │   └── lead.py
│   │
│   ├── routes/
│   │   ├── leads.py
│   │   └── approvals.py
│   │
│   ├── tools/
│   │   └── crm_tools.py
│   │
│   ├── tool_permissions.py
│   └── main.py
│
├── tests/
│   ├── conftest.py
│   ├── evaluation_cases.json
│   ├── evaluate_qualification.py
│   ├── test_api_validation.py
│   ├── test_approval_validation.py
│   ├── test_execution_failures.py
│   ├── test_lead_recovery.py
│   └── test_tool_permissions.py
│
├── .env.example
├── .gitignore
└── README.md
```

*The structure above highlights the main implementation files; additional project files may also be present.*

## Installation & Setup

### 1. Clone the Repository

```bash
git clone https://github.com/arpita1roy/LeadGenAI.git
cd LeadGenAI
```

### 2. Create a Virtual Environment

```bash
python -m venv venv
```

Activate it on Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### 3. Install Dependencies

If the project contains a `requirements.txt` file:

```bash
pip install -r requirements.txt
```

Otherwise, install the dependencies specified by the project.

### 4. Configure Environment Variables

Create a `.env` file in the project root and configure your Groq API key:

```env
GROQ_API_KEY=your_groq_api_key
```

Do not commit your actual `.env` file or API key to GitHub.

### 5. Run the Backend

```bash
python -m uvicorn app.main:app --reload
```

Backend URL:

```text
http://127.0.0.1:8000
```

Swagger API Documentation:

```text
http://127.0.0.1:8000/docs
```

### 6. Run the Frontend

If using the project's static HTML frontend, start its local server from the appropriate frontend directory:

```bash
python -m http.server 5500
```

Frontend URL:

```text
http://127.0.0.1:5500
```

## Testing

Run the complete automated test suite:

```bash
pytest -v
```

### Test Coverage

- API input validation
- Missing lead handling
- Approval request validation
- Tool permission enforcement
- Agent execution failure propagation
- Lead creation and qualification
- AI failure recovery
- Requalification success and failure
- Duplicate lead prevention

**Latest test result: 15 tests passed.**

Run the real Groq qualification evaluation:

```bash
python tests/evaluate_qualification.py
```

This evaluation requires a valid Groq API key and network connectivity.

## Reliability & Security Considerations

- LLM execution uses configured timeout and retry settings.
- Tool access is restricted through a centralized permission policy.
- Sensitive CRM status updates require an approval workflow.
- Qualification failures do not automatically discard saved lead records.
- Duplicate email addresses are rejected.
- API keys and environment-specific secrets should remain outside version control.

**Current scope:** This is a local project implementation. It does not include a complete authentication and approver-identity authorization system, so the approval workflow should not be considered production-secure.

## Future Enhancements

- User authentication and role-based access control.
- Email and calendar integration for automated follow-ups.
- Additional CRM integrations.
- More extensive evaluation datasets and LLM quality metrics.
- Production database integration.
- Deployment using Docker and cloud infrastructure.
- Advanced monitoring and performance dashboards.



*LeadGen AI — Building reliable, controlled, and intelligent agentic CRM automation.*
