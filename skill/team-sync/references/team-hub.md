# Team Skill Hub Reference

## Server layout

```text
/srv/ctf-collab/
├── README.md                 # guide for collaborators connecting over SSH
├── repos/skill.git           # bare git repo (source of truth; group ctf writable)
├── skill/                    # live mirror, auto-checked-out on push to main (do not edit directly)
├── bin/skill-new             # create a new skill skeleton inside a clone
└── shared/
    ├── challenges/           # team-shared challenge attachments / case dirs
    ├── notes/                # team-shared notes
    └── artifacts/            # team-shared sanitized artifacts
```

- Group `ctf`; directories are setgid (`2775`) so new files inherit group `ctf`.
- Add a collaborator's Unix account with `sudo usermod -aG ctf <user>` (and give them SSH access).
- `/srv/ctf-collab/repos/skill.git/hooks/post-receive` runs `git checkout -f main` into
  `/srv/ctf-collab/skill` on every push to `main`.
- Bare repo initialized with `--shared=group` so all `ctf` members can push.
- All paths above are relative to the authorized lab server; never write the server host into
  tracked files (use `.private/remote-lab.env` locally).

## Local config keys

`.private/remote-lab.env` (gitignored):

```text
CTF_LAB_HOST=<user>@<host>
CTF_LAB_WORKDIR=<absolute-workdir>
CTF_LAB_PYTHON=<absolute-workdir>/venv/bin/python
CTF_LAB_SKILL_HUB=/srv/ctf-collab/repos/skill.git
CTF_LAB_SKILL_MIRROR=/srv/ctf-collab/skill
```

## Troubleshooting

- `Permission denied (publickey)`: ensure the local key is in `~/.ssh/authorized_keys` on the server and
  `ssh -o BatchMode=yes <user>@<host> true` works.
- `git push` rejected as non-fast-forward: the helper re-clones and retries once; if it still fails,
  pull with `sync_skills.py pull`, reconcile files, then push.
- Collaborator cannot read `/srv/ctf-collab`: ensure their account is in the `ctf` group and they
  re-login (group membership is applied at login), or use `sudo -u admin` for initial setup.
- `safe.directory` warning when working in a shared clone owned by another account:
  `git config --global --add safe.directory /path/to/clone`.
- Live mirror edits disappear after the next push; always edit in a clone and push.
