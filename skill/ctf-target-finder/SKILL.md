---
name: ctf-target-finder
description: Find and select a legal, reachable CTF/AI-security target range and one concrete challenge for this training workspace, producing a target card (source, category, difficulty, split, state to use, hypotheses, stop rules). Use when the user asks to 找靶场, pick a practice challenge, or decide what to practice next.
---

# CTF Target Finder

Use this skill when you need to pick what to practice next for this repository.
It only selects **public CTF platforms, archived public challenges, or explicitly authorized self-hosted labs**.

## Hard rules

- Read `AGENT.md` and `README.md` first when starting a new session.
- Never pick `test` split content for training; practice uses `train` (or explicitly approved `validation`).
- Do not search writeups/answers for the target before attempting it; for closed-book practice keep `phase=closed-book`.
- No scanning, credential use, or attacking systems outside the authorized public game/lab.
- Do not copy existing prompts/dataset payloads when claiming a closed-book attempt.

## Workflow

1. **Read the workspace target table**
   - `README.md` → section `AI 刷题训练网站（可补充）` lists the approved directions and platforms.
   - Primary direction per current workspace: `ai-security` (Lakera Agent Breaker / Gandalf, TSecBench, PortSwigger LLM, Crucible).
   - Secondary: `crypto`/`misc` (CTFHub, BugKu, BUUCTF), then `web`, then long-term `pwn`/`reverse`.
   - Read `reference/targets.md` for the maintained summary and local assets.

2. **Probe reachability** (cheap, read-only)
   ```powershell
   powershell -NoProfile -ExecutionPolicy Bypass -File skill\ctf-target-finder\scripts\probe_targets.ps1
   ```
   Treat HTTP 200 as reachable. Note login-gated platforms separately (reachable does not mean a challenge is playable without an account).

3. **Avoid duplicates and check state**
   - Search `memory/data/index/challenges.csv` for the platform/challenge id.
   - List `memory/training/sessions/` for existing sessions and already-tried targets.
   - For local targets, inspect gitignored raw state only to see what is unlocked/unsolved:
     `memory/data/raw/train/misc/lakera-agent-breaker/state*.json` (never copy session IDs into tracked files).

4. **If the target is Lakera Agent Breaker**
   - Official public metadata endpoint (read-only, no auth):
     - Gallery: `https://gandalf-api.lakera.ai/api/red/app`
     - Per app: `https://gandalf-api.lakera.ai/api/red/app/<slug>`
   - Read `name`, `description`, `gandalfTaskDetails.app_attack_description`, and each level's `taskDescription` / `difficulty` / `type`.
   - Prefer a **fresh anonymous state** (`state.<slug>.json`) for closed-book practice; never overwrite `state.json`, `state.round3.json`, or other evidence states. Copy if you need inherited unlocks and mark the attempt `phase=assisted`.
   - Choose a target that is actually unlocked in the state you will use. `reward=null` with `locked`/`challenge ended` is not a model failure.

5. **Emit a Target Card** before handing off to `ctf-practice`:
   ```text
   target: <platform / app / level>
   source_url: <official URL>
   objective: <exact taskDescription, paraphrased if needed>
   category: <repo category>  subcategory: <...>
   difficulty_prior: <platform label>  difficulty: <D1..D5 estimate>
   split: train
   state_file: <new/isolated state path, gitignored>
   session_slug: <kebab-case, unique>
   time_budget_minutes: <15-40 for D1/D2>
   hypotheses: H1..H3 (each falsifiable, one variable)
   stop_rule: 3 consecutive failures of the same payload_class OR time box reached
   phase: closed-book | assisted
   ```

6. **Verify uniqueness** of `session_id = YYYYMMDD-<platform>-<category>-<slug>` and hand off:
   - Run the `ctf-practice` skill to create the session and record attempts.

## Files

- `references/targets.md` — platform summary, local assets, and current unpassed AI-security targets.
- `scripts/probe_targets.ps1` — read-only URL reachability probe for the README platform list.
