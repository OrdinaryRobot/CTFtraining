---
name: team-sync
description: Synchronize the workspace skill/ directory with the team skill hub on the shared authorized server (bare git repo + live mirror) so multiple collaborators see the same skills. Use when adding/updating skills for a team, pulling teammates' skills, or keeping local and server copies aligned.
---

# Team Skill Sync

The team shares skills through a git "skill hub" on the authorized remote server:

- Bare repo (source of truth): `/srv/ctf-collab/repos/skill.git`
- Live mirror (auto-updated by a post-receive hook): `/srv/ctf-collab/skill/`
- Shared work areas: `/srv/ctf-collab/shared/{challenges,notes,artifacts}/`
- Server-side guide: `/srv/ctf-collab/README.md`

Connection settings stay in the gitignored `.private/remote-lab.env`
(`CTF_LAB_HOST`, `CTF_LAB_SKILL_HUB`, `CTF_LAB_SKILL_MIRROR`). Never put the host into tracked files.

## Local sync (this repo)

```powershell
python skill\team-sync\scripts\sync_skills.py status
python skill\team-sync\scripts\sync_skills.py pull
python skill\team-sync\scripts\sync_skills.py push -m "docs(skill): add my new skill"
```

- `push` snapshot-copies local `skill/` into a temporary clone of the hub, commits, and pushes to `main`.
  On a non-fast-forward push it re-clones and retries (local files win for same paths).
- `pull` copies the hub `main` snapshot into local `skill/`, overwriting same-path files and keeping
  local-only files. Review diffs before committing to the main CTFtraining repo.
- Never commit `.private/remote-lab.env`.

## On the server (collaborators connected over SSH)

Read the latest shared skills directly (updated automatically on every push):

```bash
ls /srv/ctf-collab/skill
```

To contribute safely, clone once and work in your own clone:

```bash
git clone /srv/ctf-collab/repos/skill.git ~/skill-work
cd ~/skill-work
git pull --rebase
# repo root = skill/ contents: add or edit <name>/SKILL.md
git add -A && git commit -m "docs(skill): ..." && git push origin main
```

Do **not** edit `/srv/ctf-collab/skill/` directly: it is a checkout managed by the post-receive hook and
your changes there are not versioned (they will be overwritten on the next push).

## Rules

1. One skill per directory: `skill/<kebab-case-name>/SKILL.md` (optional `references/`, `scripts/`).
2. Keep skill docs self-contained and repo-relative; no secrets, tokens, private keys, plaintext flags,
   or host/user absolute paths. Use placeholders/env vars for host-specific values.
3. Pull before starting a new skill; if two people touch the same skill, resolve conflicts in git and
   keep both evidence/provenance notes rather than overwriting silently.
4. After syncing, run `ctf-python tooling\scripts\check_repo.py --strict` in the local repo.
5. Server shared dirs are group `ctf`; collaborators need to be in that group and connect over SSH.
   Only verified/evidence-backed content goes into the hub; keep session records in the main repo.

## Files

- `scripts/sync_skills.py` — stdlib-only helper: `status`, `pull`, `push`.
- `references/team-hub.md` — server layout, permissions, hook behavior, troubleshooting.
