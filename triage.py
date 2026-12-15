#!/usr/bin/env python3
"""ai-log-triage: summarize logs and suggest next steps using a local LLM (Ollama).
Usage:
  python3 triage.py --file samples/app.log
  python3 triage.py --file samples/app.log --model llama3.2
  python3 triage.py --demo   # no LLM needed, self-test
"""
import argparse, json, os, re, sys, urllib.request

PROMPT = """You are a Linux/support triage assistant.
Given the log/ticket text, reply in this exact format:
SUMMARY: <one line>
SEVERITY: <low|medium|high|critical>
LIKELY_CAUSE: <one line>
NEXT_STEPS:
- <command or action>
- <command or action>
- <command or action>

LOG:
{log}
"""

SAMPLE = """2026-06-10T10:01:01Z app[200]: ERROR connection refused to db at 10.0.0.5:5432
2026-06-10T10:01:02Z app[200]: ERROR connection refused to db at 10.0.0.5:5432
2026-06-10T10:01:03Z app[200]: WARN retrying (attempt 3)
2026-06-10T10:01:04Z app[200]: CRITICAL shutting down: cannot connect to database
2026-06-10T10:01:04Z app[200]: env=prod password=SuperSecret123 token=abc.def.ghi
"""

def redact(text):
    text = re.sub(r"\b\d{1,3}(?:\.\d{1,3}){3}\b", "<IP>", text)  # IPv4
    text = re.sub(r"(?i)(password|token|secret|api[_-]?key)\s*[:=]\s*\S+", r"\1=<REDACTED>", text)
    return text

def build_prompt(log_text):
    # keep it small for local models
    trimmed = "\n".join(log_text.strip().splitlines()[-120:])
    return PROMPT.format(log=redact(trimmed))

def call_ollama(prompt, model, host):
    url = f"{host.rstrip('/')}/api/generate"
    body = json.dumps({"model": model, "prompt": prompt, "stream": False}).encode()
    req = urllib.request.Request(url, data=body, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=120) as r:
        return json.loads(r.read().decode())["response"]

def demo():
    prompt = build_prompt(SAMPLE)
    # self-check: prompt contains the redacted log and the required headings
    assert "SUMMARY:" in prompt and "LIKELY_CAUSE:" in prompt
    assert "<IP>" in prompt, "IP should be redacted"
    assert "secret=<REDACTED>" in prompt.lower() or "password=<REDACTED>" in prompt.lower()
    assert "connection refused" in prompt.lower()
    print("== built prompt (preview) ==")
    print(prompt[:500] + "...\n")
    print("self-test: PASS (prompt built, secrets redacted). Run with --file + Ollama for real triage.")

def main():
    ap = argparse.ArgumentParser(description="LLM-powered log triage (local via Ollama).")
    ap.add_argument("--file", help="log file to triage")
    ap.add_argument("--model", default="llama3.2", help="Ollama model name")
    ap.add_argument("--host", default="http://localhost:11434", help="Ollama host")
    ap.add_argument("--demo", action="store_true", help="self-test prompt building (no LLM)")
    args = ap.parse_args()
    if args.demo: return demo()
    if not args.file: ap.error("--file is required (or use --demo)")
    log_text = open(args.file, errors="ignore").read()
    prompt = build_prompt(log_text)
    try:
        resp = call_ollama(prompt, args.model, args.host)
    except Exception as e:
        sys.exit(f"LLM call failed ({e}). Is Ollama running? Try: ollama serve && ollama pull {args.model}")
    print(resp.strip())

if __name__ == "__main__": main()
