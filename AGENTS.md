# VOYGR Prospecting (Codex / AGENTS.md)

This repo ships the Prospecting skill in two copies:

- [`skills/prospecting/SKILL.md`](skills/prospecting/SKILL.md) is used by the
  Codex plugin and skill-only installs (`install.sh`). It covers the MCP tools
  and an API-key fallback.
- [`plugins/prospecting/skills/prospecting/SKILL.md`](plugins/prospecting/skills/prospecting/SKILL.md)
  belongs to the Claude plugin, the folder submitted to the Claude plugin
  directory. It uses the MCP tools with browser sign-in only. Keep API keys,
  environment variables, scripts and `.py`/`.sh` files out of
  `plugins/prospecting/`; the directory refuses them.

Follow the skill verbatim for any request to find US local businesses, build a
lead list, or enrich places with owners, contacts, legal entity, status or
custom attributes. When you change the MCP workflow, change both copies;
`tests/test_packaging.py` checks that they match.

The plugins connect the Prospecting MCP tools at
`https://api.voygr.tech/places/mcp`. Use those tools after browser sign-in when
available. Otherwise, with the root skill only, use `VOYGR_API_KEY` (or
`PLACECALL_API_KEY`, the same account key) with the API-key workflow. Get the
user's OK before any paid step. Quote the maximum cost when the connected tool
provides one.

## Claude plugin directory release

The Claude plugin directory reads the root of the `claude-directory` branch.
That branch is generated from `plugins/prospecting/` on `main`; do not edit or
commit to it by hand. After a plugin change merges to `main`, regenerate and
push it:

```sh
git fetch origin
git subtree split --prefix=plugins/prospecting origin/main -b claude-directory-split
git push origin claude-directory-split:claude-directory
git branch -D claude-directory-split
```

The push is a fast-forward. The directory scans the new commit as a new
version.
