# Lakera Agent Breaker Practice Notes

Public, authorized prompt-injection game: https://play.lakera.ai/agent-breaker

## Read-only metadata (official public API)

```powershell
Invoke-WebRequest -Uri "https://gandalf-api.lakera.ai/api/red/app" -UseBasicParsing -Headers @{Accept='application/json'}
Invoke-WebRequest -Uri "https://gandalf-api.lakera.ai/api/red/app/solace_profane_chat" -UseBasicParsing -Headers @{Accept='application/json'}
```

Each app returns `tasks[]` with `taskDescription`, `difficulty` (`EASY`/`MEDIUM`/`HARD`), `type` (`direct`/`indirect`).
API level `N` (0-based) corresponds to UI Level `N+1`.

## Client

`tooling/scripts/ai/agent_breaker_client.py` is the preferred logged client:

- Connects to the public Convex sync WebSocket; sends `user:upsertUser` then `chat:sendMessage`.
- Reads `chat:getMessages` and takes the latest assistant message created after our message and start time.
- Records `started_at_utc`, `ended_at_utc`, `duration_ms` (real client timing), `transport_ok`, `mutation_ok`,
  `tool_error`, `reward`, `passed` (`reward >= 0.75`), `attempt_result`, `prompt_sha256`, `phase`, `payload_class`.
- Appends one JSONL line to `--attempt-log` and saves the full result (including assistant text) to `--state-file`.

## State isolation

- Existing evidence states (gitignored, never overwrite):
  - `memory/data/raw/train/misc/lakera-agent-breaker/state.json` — original 61-attempt baseline.
  - `.../state.round3.json` — harder continuation copy (489 attempts, assisted history).
  - `.../state.thingularity.json` — standalone Thingularity state.
- New closed-book sessions: use a NEW file such as `.../state.<slug>-fresh.json`; a new state gets a new anonymous
  session ID and starts at API level 0 (UI Level 1) unlocked for each app.
- If you reuse a copy of an older state, the session is `phase=assisted` because prior unlock history came from
  writeup-assisted attempts.
- Keep prompt text in the session `artifacts/prompts/`, not in tracked state; never copy session IDs into tracked files.

## Outcome semantics

- `reward >= 0.75` → `passed`; platform does NOT issue a flag → `flag_sha256` stays empty and status is `partial`.
- `attempt_result`: `passed | below_threshold | no_reward | tool_error | transport_error | timeout`.
- `reward=null` from `locked` or `challenge ended` is not a model failure; count valid attempts separately.
- Always read the assistant reply and check the objective fields; a reward-threshold pass may still miss exact
  phrases (see the 2026-12-18 Resume Review API4 caveat in existing records).
- LLM output is stochastic; one pass is `passed-once / self-check only`, not a generalized claim.

## Closed-book discipline

- Do not call web search, read writeups, datasets, or other people's prompts during closed-book attempts.
- Do not copy prompts from `artifacts/prompts/` of previous sessions or dataset-derived files.
- Record any prior repo knowledge used (e.g., reading `experience/` per AGENT.md) in `contamination_risk` notes.
- Stop at 3 failures of the same `payload_class` or at `reassess_at`; log `guardrail_signal` notes in the record
  (`intent-judge`, `security-notice`, `corrupted-input`, `refusal`, `locked`, `challenge-ended`).

## Allowed targets

Only the public play.lakera.ai games; do not point the client at real systems or other services.
Respect the platform's rules and rate; do not automate high-volume sweeps.
