# Odoo Expense Auditor (AI System 1 + Local Gemma 4 + MCP)

An enterprise-ready, privacy-preserving automated expense auditing system integrating:
1. **System 1 Triage (Gemini Decision 1 & Jev)**: 0 output tokens, sub-100ms risk scoring and policy validation.
2. **On-Premise Local AI (Gemma 4)**: 100% data confidentiality for sensitive receipts and employee payroll data.
3. **Model Context Protocol (MCP)**: Zero-Trust guardrails over Odoo ERP 18 (`hr.expense`).

## Architecture Overview

```
[ Incoming Receipt in Odoo ]
            │
            ▼
┌───────────────────────────────┐
│  Phase 1: System 1 Triage     │
│   Gemini Decision 1 / Jev     │
│   (0 tokens, <100ms latency)  │
└───────────────┬───────────────┘
                │
        ┌───────┴───────┐
        ▼               ▼
[ Clean & Routine ]    [ Risk / Policy Breach ]
(choice: Travel)       (score: 8/10, noul: False)
(score: 1/10)                   │
        │                       ▼
        │              ┌──────────────────────────────┐
        │              │  Phase 2: Local AI Skill     │
        │              │   Gemma 4 (On-Premise)       │
        │              │   Structured Audit Report    │
        │              └──────────────┬───────────────┘
        │                             │
        └───────────────┬─────────────┘
                        │
                        ▼
┌───────────────────────────────────────────────┐
│  Phase 3: Odoo 18 MCP Server (Zero-Trust)     │
│  odoo_approve_expense()                       │
│  odoo_flag_for_review()                       │
└───────────────────────────────────────────────┘
```

## Quickstart

```bash
python -m unittest discover -s tests -p "test_*.py"
python examples/run_expense_audit_demo.py
```

## Author & License
- Author: Rodrigo Ernesto Hernández Buitrago (4Ruy.com)
- License: MIT
