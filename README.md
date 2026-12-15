# ai-log-triage

A small script that sends a log snippet to a local LLM (Ollama) and asks for a triage summary: what happened, severity, likely cause, and what to check next.

The point is to speed up the first look at noisy logs — not to auto-fix anything.

## How it works
- reads a log file
- redacts obvious IPs/secrets before building the prompt
- calls a local Ollama model and prints a structured response

## Setup
```bash
# install Ollama (https://ollama.com) then:
ollama pull llama3.2
```

## Usage
```bash
python3 triage.py --file samples/app.log
python3 triage.py --file /var/log/syslog --model llama3.2
```

## Demo (no LLM needed)
```bash
python3 triage.py --demo
```
This checks prompt building + redaction on the sample log (so you can see what gets sent).

## Safety notes
- runs against a local model by default so logs don't leave the machine
- output is a hint — verify against actual logs/metrics before taking action
- redaction is basic (IPs + common secret patterns); review before using on sensitive data

## Files
- `triage.py` — CLI
- `samples/app.log` — example input

## Sample output (from `--demo`)

```
== built prompt (preview) ==
You are a Linux/support triage assistant.
Given the log/ticket text, reply in this exact format:
SUMMARY: <one line>
SEVERITY: <low|medium|high|critical>
LIKELY_CAUSE: <one line>
NEXT_STEPS:
- <command or action>
- <command or action>
- <command or action>

self-test: PASS (prompt built, secrets redacted)
```
