# Fast Mode Checklist

## Minimum front matter fields

- `schema_version`, `session_id`, `title`, `source`, `source_url`
- `category`, `subcategory`, `tags`, `difficulty`, `split: train`, `execution_mode: fast`
- `started_at`, `ended_at`, `elapsed_minutes`, `time_budget_minutes`, `reassess_at`
- `status`: `draft | solved | partial | unsolved | abandoned | blocked | invalid`
- `initial_idea`, `hypotheses` (≥1 falsifiable, with status `open|supported|refuted|inconclusive`)
- `tools_used`, `hint_level`, `hints`, `writeup_consulted`, `contamination_risk`
- `failure_reasons`, `final_solution`, `exploit_script`, `reproduction_cmd`
- `flag_sha256` (only if real flag and solved; otherwise empty)
- `verification`, `verifier`, `verified_at`, `repro_status`, `reviewed_by`
- `experience_ids`, `technique_ids`, `failure_ids`

## Commands

```powershell
. .\tooling\tools\env.ps1
ctf-python tooling\scripts\new_session.py --platform <p> --category <c> --slug <s> --split train --difficulty D1 --title "<t>" --mode fast --date YYYY-MM-DD
ctf-python tooling\scripts\loop_guard.py --log <session>\tool-log.jsonl
ctf-python tooling\scripts\check_repo.py --strict
```

## Environment troubleshooting

- If `ctf-python` / `.venv` raises odd stdlib errors such as
  `AttributeError: module 'logging' has no attribute 'Logger'` or `verify_core.py` reports
  missing `asyncio.base_events` / `typing_extensions`, the venv's base Python stdlib may be incomplete.
- Do not edit system or runtime files. Use another complete CPython 3.12 interpreter with the repo's
  installed packages on the path, for example:
  `PYTHONPATH=tooling/.venv/Lib/site-packages <complete-cpython-3.12> tooling/scripts/ai/agent_breaker_client.py ...`
- Record the workaround in `record.md` and log the failed transfer as `transport_error`, not a model failure.

## Status guidance

| Situation | status |
|---|---|
| Real flag recovered, verified, sha256 stored | `solved` |
| Some levels/parts passed, rest not (including Lakera reward passes without flag) | `partial` |
| Attempted, no pass, enough evidence | `unsolved` |
| Blocked by environment/auth/locked target before attempts | `blocked` |
| Stopped by time box with honest notes | `partial` or `abandoned` |

## Do-not list

- No plaintext flag/token/cookie/private key/email/phone/personal path in any file.
- No `test` split attempts.
- No overwriting old sessions or state files.
- No fake `verified`/`reproduced` claims without evidence.
- No pushing to `main` and no commits unless requested.
