# AutogenAI IT Support Automation POC

A Python toolkit simulating the core IT support operations for AutogenAI's London office. Demonstrates
1st/2nd line helpdesk automation: FreshService ticket triage, macOS/Windows device compliance checking,
and Microsoft 365 / Entra ID provisioning workflows.

## Modules

- `ticket_manager.py` — FreshService-style ticket queue with SLA breach detection and auto-escalation
- `device_compliance.py` — macOS/Windows MDM compliance checker (Intune-style validation)
- `m365_provisioning.py` — M365/Entra ID user lifecycle automation (onboarding/offboarding)
- `tests/` — pytest test suite (15 tests)

## Setup

```bash
pip install -r requirements.txt
pytest -q
```

## Tech Stack

Python 3.11 · pytest · macOS/Windows device management · FreshService · Microsoft Intune · Entra ID · M365
