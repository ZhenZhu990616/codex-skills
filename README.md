# codex-skills

Shareable Codex skills collected from a local Codex setup.

## Repository layout

- `skills/`: visible skills copied from `~/.codex/skills`
- `scripts/sync_skills.sh`: re-sync local skills into this repository

## Sync rules

- Hidden/system directories are not copied
- Runtime caches and bundled weights are excluded
- Existing skill folders in this repository are updated in place

## Usage

```bash
./scripts/sync_skills.sh
```
