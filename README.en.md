# team-os (English quickstart)

**team-os turns Claude Code into a team of specialists:** 132 agents and 144 skills in 17 squads (dev, sites, SEO, security, social, ads, PM, sales, brand, finance, legal, robotics, books), designed for Claude Code **Agent Teams**. The full documentation is in Portuguese: [README.md](./README.md).

## Start in 5 minutes

1. Install Claude Code (desktop app, **Code** tab, or terminal) plus `git`, `bash` and `python3`. After cloning, run `bash .claude/skills/team-os-creator/scripts/preflight.sh` to see what is missing.
2. Clone next to your projects: `git clone https://github.com/joaoguirunas/team-os.git "0 | Centro de Treinamento"`.
3. Open that folder (the "CT") in Claude Code and run `/team-os-creator *install`: pick the project and squads, review the preview, confirm.
4. Open the **project** folder and run `/team-os`. The first run may ask for a fresh session to enable Agent Teams.
5. State your goal; it proposes a small team and creates nothing without your OK.
6. At the end of a round it writes `docs/smart-memory/RETOMADA.md`; next time run `/team-os *retomar` to resume.
7. Optional: `/team-os *tdah` (short answers), `/sala-de-controle` (live dashboard at `127.0.0.1:8787`).

## Platforms

| OS | Pack | Control Room / Ganga (voice assistant) |
|---|---|---|
| macOS | Full | Full |
| Linux | Full (CI on ubuntu) | Partial (dashboard, no voice/claps) |
| Windows (WSL) | Full inside WSL | Partial, as on Linux |

## New account or new machine

Re-run `/team-os-creator *install` (it also registers the session-title hook in `~/.claude/settings.json`, with a backup, idempotently), optionally `/team-os *tdah`, then `/team-os *retomar` to continue from `RETOMADA.md`. `bash .claude/skills/team-os/scripts/export-auto-memory.sh` only lists the Claude auto-memory notes that could become `decisions/` entries; it never moves or deletes anything.

## Links

- Full docs (pt-BR): [README.md](./README.md) · [Install and update](./README.md#instalar-e-atualizar)
- Catalogs: [agents](./docs/catalogo-agentes.md) · [skills](./docs/catalogo-skills.md) · [agents page](./docs/agentes.html)
- [CONTRIBUTING.md](./CONTRIBUTING.md) · [MAINTAINERS.md](./MAINTAINERS.md) · [CHANGELOG.md](./CHANGELOG.md) · [LICENSE](./LICENSE)
