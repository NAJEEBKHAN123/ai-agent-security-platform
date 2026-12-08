# AI Agent Security Platform
**A Framework for Detecting and Preventing Prompt Injection and Unsafe AI Agent Actions**
**Course: Cyber Security (BSIT) | Topic #19: AI Agent Security Testing Framework | Semester Project Proposal**
**Group Members:** Najeeb Ullah (Roll No: 84) | Afzal Amin (Roll No: 98)
**Supervisor:** Dr Arbab Waseem Abbas | **Submission Date:** October 2026
**Department:** BSIT (Cyber Security)

---

### 1. Project Overview & Problem Statement
Autonomous AI agents powered by Large Language Models (LLMs) can now do real computer tasks on their own. Instead of answering basic questions like simple chatbots, these AI agents run database searches, call web APIs, edit files, and automate business tasks. But modern AI agents have a big security flaw: they cannot tell the difference between trusted system instructions and untrusted user text. Because of this, normal firewalls fail completely, since attacks look like everyday human words. Attackers use these gaps to cause harm through key risks from the OWASP Top 10 for LLMs:
**Prompt Injection (LLM01):** Tricky commands or hidden text in files that fool the AI into breaking rules and doing bad actions;
**Excessive Agency (LLM08):** AI agents doing risky actions without checking if the user actually has permission;
**Sensitive Information Disclosure (LLM02):** Prompts that fool the AI into leaking secret passwords, API keys, or private records; and
**Memory Manipulation:** Bad text that stays in AI memory, causing the agent to make unsafe choices later.
The AI Agent Security Platform builds a safety shield around the agent. It checks all user prompts, scores danger, stops unauthorized tools, asks humans before dangerous steps, and cleans private data from final answers.

### 2. Major Architectural Modules (10 Core Modules)
**M1 (Autonomous Agent Runtime):** Safe computer space where the AI agent plans steps and completes tasks within strict safety limits.
**M2 (Prompt Injection Detector):** Fast scanner that spots jailbreaks, persona tricks like DAN, hidden commands, and bad text in files.
**M3 (Risk Scoring & Classification):** Automatic tool that rates prompt danger from 0 to 100 into Safe, Low, Medium, High, or Critical.
**M4 (Tool Access Control):** Role-based permission system (USER, REVIEWER, ADMIN) that stops agents from using tools they should not use.
**M5 (Agent Action Monitoring):** Live tracker that watches tool calls, logs arguments, records exact times, and checks security rules.
**M6 (Output DLP Scanner):** Output scanner that checks AI answers to hide private data, passwords, and test keys (`DEMO_SECRET_...`).
**M7 (Human-in-the-Loop Review):** Review system that stops risky tasks and waits for a human analyst to approve or reject them with notes.
**M8 (SOC Console & Simulator):** Visual screen showing security graphs, logs, and a built-in attack tool with 16 test scenarios.
**M9 (Threat Intelligence):** Scanner that checks web links, bad IP addresses, and known attack words to block dangerous web sources.
**M10 (Agent Memory Security):** Defense tool that cleans stored conversation data so bad input cannot poison future agent choices.

### 3. Functional Capabilities (19 Requirements: FR-01 to FR-19)
The platform delivers 19 clear and verifiable functional requirements across four operational security pillars:
**(1) Authentication & Governance (FR-01 to FR-04):** User login with tokens, user roles, security rules, and tool rights.
**(2) Ingress Inspection & Risk Scoring (FR-05 to FR-08):** Checking prompts before execution, spotting attack patterns, scoring risk 0 to 100, and tagging severity.
**(3) Execution Sandboxing & Human Oversight (FR-09 to FR-13):** Blocking forbidden tools, checking tool inputs, holding risky actions for human approval, and stopping bad actions.
**(4) Data Leakage Prevention & Audit Telemetry (FR-14 to FR-19):** Hiding private data, saving permanent activity logs, showing live charts, and running automated attack tests.

### 4. Technical Architecture & Technology Stack
**Backend Framework:** Python 3.14, FastAPI for fast web services, SQLAlchemy for database work, and Pydantic for data format checks.
**Database & Storage:** SQLite database to store user accounts, access rules, waiting review requests, and permanent activity records.
**AI & Detection Engine:** Groq Cloud API using the LLaMA 3.3 70B model, paired with fast pattern rules for quick security detection.
**Frontend SOC Console:** React, Tailwind CSS, Lucide Icons, and Recharts (clean WhiteYellow and WhiteDark dashboards for security teams).
**Testing & Verification:** Pytest (41 automated unit and integration tests) and an automated attack tool with 16 test scenarios.

### 5. Methodology, Expected Outcomes & Academic Deliverables
The platform will be tested against 16 real-world prompt injection and agent hijacking attack tests to show that it can stop threats accurately without slowing down normal user requests (<50ms per check). The project will deliver all required course deliverables: (1) full working source code, (2) organized GitHub code repository, (3) project progress report, (4) IEEE-format final research report (with 15+ academic references), and (5) a 10-minute presentation and demo video.