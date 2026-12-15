# ai-log-triage

AI-powered support triage: feed logs or a ticket description, get a probable cause, severity, and next steps. Runs locally with Ollama (no log data leaves the machine).

## What it does
- Summarizes noisy error logs and suggests likely root cause + next Linux commands for a support engineer.

## Tech stack
- Python
- Ollama (local LLM, default) — OpenAI-compatible endpoint optional
- stdlib / requests

## Key features
- `python triage.py --file app.log` -> structured output (summary, likely cause, severity, suggested commands)
- Versioned prompt template
- Basic redaction of IPs/secrets before sending to model
- Sample logs included

## Quick start
```bash
# install Ollama and pull a model
ollama pull llama3.2
python triage.py --file samples/app.log
```

## Safety / limits
- Local-first to avoid data leakage; human verifies before running commands.
- LLM output can be wrong — treat as a hint, not authority.

## README outline / next
- [ ] add triage.py + prompt template
- [ ] sample input/output
- [ ] redaction rules

## Resume bullet
Built a local-LLM log/ticket triage tool (Ollama, Python) that summarizes errors and suggests next-step Linux commands, cutting initial triage effort.
