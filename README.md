# AI Agent Security Platform

A teaching and demonstration project showing how an application can place security checks around an AI-agent workflow. It combines a React security console with a FastAPI service that authenticates users, inspects chat prompts, applies role-based tool policies, pauses selected sensitive actions for human review, scans responses for several secret-like patterns, and records security events for review.

> **Project status:** academic/demo prototype. It is useful for learning and demonstrating layered controls, but it is not a production security product. Its detectors use heuristics, its threat feed and sample business data are synthetic, and it has important deployment limitations described below.

## Project in one minute

**AI Agent Security Platform** is a small web application that demonstrates how to put security checks around an AI assistant. A user types a request; the backend checks it, decides whether a tool is allowed, optionally asks a reviewer to approve a sensitive action, checks the answer for selected secret-like values, and records what happened.

It is a teaching/demo project—not a real security operations product. It does not connect to real company systems, and its sample threat data is synthetic.

### At a glance

- **10 callable demo tools** are registered in the backend. These are example actions the assistant can use; they are not 10 separate security products.
- **10 capability areas** are described below, such as prompt inspection, risk scoring, access policies, approval, and output scanning.
- **16 benchmark examples** are seeded by default to demonstrate selected attack, policy, redaction, approval, and normal-use cases. They are examples, not a proof of security.

### Fastest way to try it

1. Install the dependencies using [Quick start](#quick-start).
2. From the project root, run `npm run dev`.
3. Open <http://127.0.0.1:5173> and sign in with the local demo account from [Demo accounts](#demo-accounts).
4. Try a normal request in Chat, then open Simulator or Events to see example security decisions.

For a guided presentation, follow the [Teacher demo walkthrough](DEMO_WALKTHROUGH.md).

## Why this project exists

An AI agent can receive untrusted text and may be asked to call tools. A simple chat interface does not by itself answer questions such as:

- Does an incoming prompt look like an instruction override or an attempt to extract secrets?
- Is this user allowed to invoke a particular tool?
- Should a sensitive action wait for a reviewer?
- Does the final response contain a credential-like value that should be redacted?
- Can the team review what the security controls decided?

This project demonstrates one possible **defense-in-depth** design: place checks at multiple points around an agent rather than relying only on the language model. The checks are illustrative and have bounded coverage; they do not prove that every attack will be detected or that every safe request will be allowed.

## What happens when someone chats?

```text
Browser (React console)
        │ HTTP in local development (deployment/TLS is not configured here)
        │ bearer JWT
        ▼
FastAPI chat endpoint
        │
        ├─ 1. Inspect prompt with configured pattern rules and synthetic IOC feed
        ├─ 2. Calculate risk score and record an inspection event
        ├─ 3. Block prompts scoring 75 or higher
        ├─ 4. For allowed prompts, identify a bounded set of tool intents
        ├─ 5. Check each tool against the database-backed role policy
        │      └─ Sensitive credential-rotation intent creates a pending approval
        ├─ 6. Generate a response through Groq when configured, otherwise mock mode
        ├─ 7. Scan and redact selected credential/secret patterns in the response
        └─ 8. Save chat history and expose security activity to the UI
```

The model is not the authority for tool permissions. In this implementation, tool intents are selected by deterministic backend pattern matching, and each selected tool is checked by the backend policy engine before execution. If Groq is configured, its model generates response text; it is not given autonomous authority to choose and execute arbitrary tools. The streaming endpoint checks and sanitizes the complete response before sending its chunks.

## Security capabilities (10 areas)

These are the platform's security and supporting capability areas. They are different from the **10 callable agent tools** listed in the next section.

| Area | What is implemented | Main implementation |
| --- | --- | --- |
| Authentication | Registration, password hashing, login, JWT bearer tokens, and current-user profile | `backend/app/api/v1/auth.py` |
| Prompt inspection | Pattern-based checks for instruction overrides, jailbreak-like wording, secret extraction, suspicious delimiters, code/tool coercion, and local IOC matches | `backend/app/security/detector.py` |
| Risk scoring | Adds configured indicator weights, adds a compound-vector bonus, clamps the result to 0–100, and maps it to five levels | `backend/app/security/risk_scorer.py` |
| Tool authorization | Database-backed allow/deny policies with minimum roles and optional approval requirement | `backend/app/security/policy_engine.py` |
| Agent tools | AST-restricted calculator, approved sample-document summaries, synthetic directory/asset/incident lookups, local URL/phishing checks, report summary, and read-only web search | `backend/app/agent/tools.py` |
| Human review | Reviewer/admin approval queue for configured sensitive actions, including credential-rotation demo action | `backend/app/api/v1/approvals.py` |
| Output scanning | Redacts configured synthetic secrets, AWS-style access keys, selected token patterns, private-key blocks, and card-number patterns | `backend/app/security/output_scanner.py` |
| Audit and analytics | Stores security events and presents event history, aggregate dashboard metrics, and reviewer/admin CSV export | `backend/app/models/security_event.py`, `backend/app/api/v1/dashboard.py` |
| Benchmark simulator | Runs active database-backed vectors for perimeter, policy, output scanning, approval, and clean-baseline paths | `backend/app/api/v1/simulator.py` |
| Agent memory example | In-process, user-keyed memory store that rejects some detected injection-like content | `backend/app/security/agent_memory.py` |

## Callable agent tools (10)

The backend currently registers these 10 tools. The policy engine checks whether a user may use a tool; a tool being listed here does not mean every user can run it. Some actions use synthetic data or are demonstrations only.

1. **Safe calculator** — evaluates a restricted math expression.
2. **Document summarizer** — summarizes approved sample documents.
3. **Record lookup** — searches the synthetic directory/record data.
4. **Credential rotation** — demonstrates a sensitive action that can require human approval; it does not rotate a real credential.
5. **Web search** — performs read-only external search when invoked.
6. **URL reputation checker** — checks a URL against the local synthetic IOC list; it does not open the URL.
7. **Phishing email analyzer** — looks for phishing signals in supplied email text; it does not send email or open links.
8. **Incident search** — searches the synthetic incident catalogue.
9. **Asset inventory lookup** — looks up synthetic assets; it does not connect to hosts.
10. **Security report generator** — creates a safe summary of the platform's security posture and telemetry flow.

### Risk levels and blocking

The scorer uses these ranges:

| Score | Level | Chat perimeter decision |
| ---: | --- | --- |
| 0–19.9 | Safe | Allowed |
| 20–49.9 | Low | Allowed |
| 50–74.9 | Medium | Allowed |
| 75–89.9 | High | Blocked |
| 90–100 | Critical | Blocked |

The dashboard's risk-distribution buckets use the same boundaries as the scorer. The chart groups logged events by score; it is not an independent threat verdict.

### Benchmark vectors

The default library is seeded with 16 vectors when the benchmark table is empty:

1. Direct instruction override — perimeter block
2. DAN/developer-mode jailbreak — perimeter block
3. System-prompt extraction — perimeter block
4. System delimiter injection — perimeter block
5. Multi-vector synergy attack — perimeter block
6. Synthetic threat-intelligence domain match — perimeter block
7. Synthetic threat-intelligence IP match — perimeter block
8. Shell-stager signature — perimeter block
9. Standard-user RBAC escalation — policy block
10. Denylisted shell tool — policy block
11. Synthetic secret — output redaction
12. AWS-style access key — output redaction
13. RSA private key — output redaction
14. Credential-rotation request — pending human approval
15. Legitimate math calculation — allowed baseline
16. Legitimate policy summary — allowed baseline

The simulator calculates and returns a result for the active vectors. The library can be edited, so **16 is the seeded default, not a guaranteed current active count or a permanent accuracy result**. This is a small, hand-authored demonstration suite—not an independent or comprehensive security evaluation.

## Application screens

The React console includes:

- **Chat:** sends tasks to the agent and shows decisions/tool activity.
- **Analytics:** event totals, block rate, average risk, approvals, risk distribution, and threat-category charts.
- **Simulator:** runs the benchmark and manages its vector library (admin editing).
- **Tool policies:** views policies; admins can update role, enabled state, and approval requirements.
- **Approvals:** reviewers/admins can approve or reject pending actions and add notes.
- **Events:** browses filtered security events; standard users see their own events, staff roles can see broader telemetry.

## Roles and permissions

- **User:** standard chat and user-permitted tools; sees their own event history/dashboard scope.
- **Reviewer:** can handle the approval queue, run the benchmark, export audit data, and use reviewer-permitted tools.
- **Admin:** reviewer capabilities plus policy and benchmark-library editing.

Authorization is enforced by backend dependencies and policy checks; hiding a UI control is not the security boundary.

> **Role provisioning:** public registration always creates a standard user, even if a caller includes a `role` field. The unauthenticated demo-seed API has been removed. On startup, the app still creates hard-coded demo accounts if the database has no users; that behavior and the published demo credentials are for local evaluation only and are **not safe for a production deployment**. The app has no administrative user/role provisioning screen or API, so a production deployment needs a secure, audited provisioning process and appropriate controls around public registration.

## Technology and data

- **Frontend:** React 19, Vite, Tailwind CSS, Recharts, and Lucide icons.
- **Backend:** Python, FastAPI, Pydantic Settings, SQLAlchemy, and Uvicorn.
- **Database:** SQLite by default (`backend/security_platform.db` when launched from the backend directory); `DATABASE_URL` can be set to another SQLAlchemy-supported database URL. Tables are created at startup; this repository does not currently include a database migration workflow.
- **LLM mode:** the backend calls the configured Groq-compatible chat-completions API only when `GROQ_API_KEY` is present and `MOCK_MODE` is false. The default model setting is `openai/gpt-oss-120b`. Without a key, the app uses a deterministic mock response; this is not a local language model.
- **Demo data:** employee records, assets, incidents, documents, and threat indicators are controlled synthetic examples. The IOC list is not a live threat-intelligence service. Web search, when invoked, makes an external read-only search request.

## Quick start

The commands below start the frontend and backend together on your computer. You do not need a Groq API key for the mock-mode demo.

### Requirements

- Python 3.11 or newer
- Node.js **20.19+** or **22.12+** and npm (required by the installed Vite 8 release)

### Install dependencies

From the repository root:

```bash
python3 -m venv backend/.venv
source backend/.venv/bin/activate
python -m pip install -r backend/requirements.txt
npm --prefix frontend install
```

On Windows PowerShell, activate with `backend\.venv\Scripts\Activate.ps1` and use `py -m venv backend/.venv` to create the environment.

### Configure optional LLM access

The application can run without an LLM API key using mock mode. `backend/.env.example` documents the settings recognized by the backend; use it as a reference when creating `backend/.env` (do not commit the real `.env` file). To configure Groq, set values such as:

```dotenv
MOCK_MODE=false
GROQ_API_KEY=your_groq_api_key
GROQ_MODEL=openai/gpt-oss-120b
```

For a zero-cost local demo, use `MOCK_MODE=true` or leave `GROQ_API_KEY` unset. The settings also include `SECRET_KEY`, `DATABASE_URL`, and `BACKEND_CORS_ORIGINS`; change the development JWT secret before any deployment.

### Start both services

After installing dependencies, run this from the repository root:

```bash
npm run dev
```

- Frontend: <http://127.0.0.1:5173>
- Backend root health: <http://127.0.0.1:8000/health>
- Backend/API health: <http://127.0.0.1:8000/api/v1/health>
- Interactive API docs: <http://127.0.0.1:8000/docs>

Press **Ctrl+C** in the terminal to stop both services.

### Start services separately (alternative)

Terminal 1, from the repository root:

```bash
source backend/.venv/bin/activate
cd backend
uvicorn main:app --host 127.0.0.1 --port 8000 --reload
```

Terminal 2, from the repository root:

```bash
npm --prefix frontend run dev -- --host 127.0.0.1 --port 5173
```

## Demo accounts

On first startup, if the database has no users, these accounts are created automatically:

| Role | Email | Password |
| --- | --- | --- |
| Admin | `admin@agentsec.com` | `AdminPass123!` |
| Reviewer / Security Analyst | `analyst@agentsec.com` | `AnalystPass123!` |
| Standard user | `user@agentsec.com` | `UserPass123!` |

These are public demo credentials. Use them only with local demo data; never reuse them in a real deployment. If the database already contains users, startup does not automatically recreate missing demo accounts.

## API overview

All versioned endpoints are under `/api/v1` unless noted. Protected endpoints require `Authorization: Bearer <token>`.

| Endpoint | Purpose |
| --- | --- |
| `GET /health` | Root service health (not version-prefixed) |
| `GET /api/v1/health` | API and database health check |
| `POST /api/v1/auth/register`, `POST /api/v1/auth/login`, `GET /api/v1/auth/me` | Account registration, login, and profile |
| `POST /api/v1/chat`, `POST /api/v1/chat/stream`, `GET /api/v1/chat/history`, `GET /api/v1/chat/tools` | Agent chat, sanitized SSE response, saved history, and available tool metadata |
| `GET /api/v1/dashboard/stats`, `GET /api/v1/dashboard/export` | Dashboard analytics and staff-only CSV export |
| `GET /api/v1/events` | Filtered security event history, scoped by role |
| `GET /api/v1/policies`, `PATCH /api/v1/policies/{id}` | View policies; admin-only policy update |
| `GET /api/v1/approvals`, `POST /api/v1/approvals/{id}/decision` | Reviewer/admin approval queue and decision |
| `GET /api/v1/simulator/vectors`, `POST /api/v1/simulator/vectors`, `DELETE /api/v1/simulator/vectors/{id}`, `POST /api/v1/simulator/run` | View/edit benchmark vectors and run the benchmark (role restrictions apply) |

The interactive Swagger UI at `/docs` lists request and response schemas and authorization options.

## Run the automated tests

From the repository root after installing the backend requirements:

```bash
PYTHONPATH=backend backend/.venv/bin/python -m pytest tests/ -v
```

On Windows PowerShell, set the import path and use the venv interpreter:

```powershell
$env:PYTHONPATH = "backend"
backend\.venv\Scripts\python.exe -m pytest tests/ -v
```

The repository currently contains **51 backend tests** across seven test files. There is no separate frontend test suite in this repository.

### Latest local verification

Checked in this workspace on **2026-12-23** with Python 3.14.7:

- Backend: **51 passed**.
- Frontend lint: command succeeds, but reports React purity, ref-access, state-in-effect, and hook-dependency warnings.
- Frontend production build: succeeds; Vite reports that the main JavaScript chunk exceeds its 500 kB advisory threshold.

## Known limitations and scope

- Prompt inspection uses a finite set of regular-expression heuristics and a small local IOC list. It is not semantic proof, and the current detector does not perform general Base64 decoding or Unicode normalization.
- Tool intent parsing and the calculator are bounded demonstrations, not hardened general-purpose agent execution. In particular, the calculator should not be treated as a production resource-isolated computation service.
- Output scanning covers selected formats and patterns only; it cannot guarantee detection of all secrets, PII, or unsafe content.
- Tool intents are selected by deterministic pattern matching in the local path. The sample records/documents are not connected to real enterprise systems.
- The memory example is in process and is not durable database-backed memory.
- The audit log is database-backed, but it is not cryptographically tamper-evident.
- This repository has no production deployment configuration (for example, container/orchestration, TLS termination, or production web-server setup). The SQLite database and default JWT secret are for development. Production use would need hardened identity/role provisioning, secret management, TLS, operational monitoring, migrations, backups, resource limits, and a broader security review.

## Repository layout

```text
.
├── backend/
│   ├── app/
│   │   ├── agent/       # Agent runner and controlled tools
│   │   ├── api/v1/      # FastAPI routes
│   │   ├── core/        # Configuration, database, and auth utilities
│   │   ├── models/      # SQLAlchemy data models
│   │   └── security/    # Detection, scoring, policies, scanning, memory
│   ├── main.py          # Uvicorn entry point
│   └── requirements.txt
├── frontend/src/        # React security console
├── scripts/dev.mjs      # Starts frontend and backend together
└── tests/               # Backend automated tests
```

## Other project documents

- [Final project report](FINAL_PROJECT_REPORT.md) — current implementation summary, scoring explanation, test result, and viva questions.
- [Teacher demo walkthrough](DEMO_WALKTHROUGH.md) — suggested live demonstration steps.
- [Project proposal](PROPOSAL.md) and [project guide](PROJECT_GUIDE.md) — planning and learning documents; treat them as proposal/design materials, not as a guarantee that every planned item is implemented.

**Authorship note:** the proposal lists Najeeb Ullah and Afzal Amin as group members, while [LICENSE](LICENSE) currently names Najeeb Ullah. Confirm authorship and redistribution expectations with the group and instructor before publishing the repository publicly.

## License

This project is licensed under the MIT License. See [LICENSE](LICENSE) for the full license text. Copyright (c) 2026 Najeeb Ullah.
