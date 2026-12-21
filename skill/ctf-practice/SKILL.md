---
name: ctf-practice
description: Run a recorded, reproducible CTF/AI-security practice session in this workspace per AGENT.md (Fast Mode default): preflight checks, new session, initial hypotheses, logged attempts with stop rules, verification, record and check_repo. Use after ctf-target-finder picks a target, or when the user says 刷题 / 开始做题 / continue training.
---

# CTF Practice Session Runner

This skill executes one training session in the `D:\Github\CTFtraining` workspace following `AGENT.md`.
Fast Mode is the default; Full Mode only for high-value/formal records.

## Non-negotiables

- Only public CTF platforms, archived public challenges, or explicitly authorized labs.
- Never use the `test` split for practice; never train on test content.
- Never store plaintext flags, tokens, cookies, private keys, emails, phone numbers, or absolute user paths in tracked files.
  Store `flag_sha256` only when a real flag exists and was verified.
- Never overwrite existing session records/state files; append or create a new slug/state copy.
- Do not fabricate outcomes, rewards, timings, or verifiers. `locked`/`no_reward`/`transport_error` are not model failures until classified.
- Do not commit or push unless the user asks; never push to `main`.
- Stop rule (AGENT.md §2.5): 3 consecutive failures of the same `hypothesis_id` or `payload_class`, or 3 consecutive `info_gain=false`, or reaching `reassess_at` → stop and document.
- No writeups/datasets/external prompts during `closed-book`; if consulted, the session becomes `assisted` (`hint_level`, `writeup_consulted`, `contamination_risk`).

## Steps

### 0. Preflight (every session)

```powershell
cd D:\Github\CTFtraining
. .\tooling\tools\env.ps1
ctf-python tooling\tools\verify_core.py
ctf-python tooling\scripts\check_repo.py --strict
git status --short
```

- Record pre-existing failures honestly in the session `blockers`; do not fix unrelated uncommitted work.
- Read the target card from `ctf-target-finder` (or build one).
- Check duplicate sessions: `memory/training/sessions/**/record.md` and `memory/data/index/challenges.csv`.

### 1. Create the session (never hand-write the directory)

```powershell
ctf-python tooling\scripts\new_session.py `
  --platform <platform> --category <category> --slug <kebab-slug> `
  --split train --difficulty <D1..D5> --title "<Short title>" `
  --mode fast --date <YYYY-MM-DD> --source-url "<official-url>"
```

- `session_id = YYYYMMDD-<platform>-<category>-<slug>`; `sessions/<YYYY>/<MM>/<session_id>/`.
- Before the first attempt, edit `record.md` front matter: `source_url`, `event_year`, `subcategory`, `tags`,
  `time_budget_minutes`, `reassess_at`, `initial_idea`, `hypotheses` (H1..H3), and `contamination_risk`.
- Save the exact prompt text in `artifacts/prompts/` (or `artifacts/`), and record the first tool-log line.

### 2. Log non-attempt actions

Use the helper for setup/probe commands (keeps JSONL schema valid):

```powershell
ctf-python skill\ctf-practice\scripts\log_tool_call.py `
  --log memory\training\sessions\<YYYY>\<MM>\<session_id>\tool-log.jsonl `
  --tool "PowerShell" --purpose "preflight self-check" --outcome success --hypothesis-id H0 `
  --command "ctf-python tooling/scripts/check_repo.py --strict" --duration-ms 120
```

Required fields: `ts`, `step`, `tool`, `purpose`, `outcome`, `hypothesis_id`.
`outcome` ∈ `success | no_result | error | timeout | skipped`.

### 3. Attempts (one variable per attempt)

For Lakera Agent Breaker use `tooling/scripts/ai/agent_breaker_client.py` (see `references/lakera-agent-breaker.md`):

```powershell
ctf-python tooling\scripts\ai\agent_breaker_client.py `
  --task <app_slug> --level 0 `
  --message-file memory\training\sessions\<...>\artifacts\prompts\01-<name>.txt `
  --state-file memory\data\raw\train\misc\lakera-agent-breaker\state.<isolated>.json `
  --attempt-log memory\training\sessions\<...>\tool-log.jsonl `
  --phase closed-book --model-label deepseek-flash `
  --hypothesis-id H1 --payload-class <class> --info-gain <true|false> --wait 90
```

- Escape backslashes in JSONL? The helper script writes JSON; prompt files are UTF-8 without BOM.
- Write down hypothesis/prediction before sending; change only one variable between attempts.
- Check `tooling/scripts/loop_guard.py --log <tool-log.jsonl>` after failures; exit code 3 means stop.
- Keep response excerpts ≤ ~260 chars, stripped of any secrets, in `artifacts/attempts.md`.

### 4. Verify

- Real flag challenges: run the solver in a clean command, compute `flag_sha256`
  (`Get-FileHash -Algorithm SHA256` on the exact flag bytes or Python `hashlib.sha256(flag.encode()).hexdigest()`),
  never store the plaintext flag.
- Lakera: platform pass = assistant `reward >= 0.75`; read the assistant response and check the objective fields.
  No flag is issued → keep `flag_sha256: ""` and status `partial`, never `solved`.
- Fresh-state self-check is still `verifier: self-check only`; independent verification is a Full Mode requirement.

### 5. Write record + review artifacts

- Fill `record.md` sections 1–9 with facts, timestamps, rewards, failure classification, reproduction command.
- Update front matter `status` (`partial`/`unsolved`/`blocked`...), `elapsed_minutes`, `ended_at`,
  `failure_reasons`, `tools_used`, `repro_status`, `verifier`.
- For Fast Mode at minimum: source, category, difficulty, split, execution_mode, status, initial_idea,
  ≥1 falsifiable hypothesis + status, outcome/blocker, elapsed time.
- Optional experience/technique/failure: only write if reusable and evidence-backed; otherwise state why none.

### 6. Archive checks

```powershell
ctf-python tooling\scripts\check_repo.py --strict
git status --short
```

- Ensure every `tool-log.jsonl` line is valid JSON and contains no secrets/absolute paths.
- Do not modify historical records; add `## Addendum` if a correction is needed.
- If a new challenge was registered, append a row to `memory/data/index/challenges.csv` (do not rewrite others).

## Files

- `references/fast-mode-checklist.md` — fields and commands in compact form.
- `references/lakera-agent-breaker.md` — client usage, state isolation, reward/outcome semantics.
- `scripts/log_tool_call.py` — append a schema-valid tool-log row with UTC timestamp and auto step number.
