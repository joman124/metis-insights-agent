# Third-party skills in this folder

These folders are copied unchanged from other projects, at a pinned version.
Don't edit them in place: an edit is lost at the next update and hides what
changed upstream.

## archify, archify-pr

- Source: https://github.com/tt-a1i/archify, version 3.4.0, commit
  `7b8bf79125ce839b775cb5d538976f041ebaa3e2` (2026-12-20). Apache-2.0 and MIT;
  see each folder's `LICENSE` and `NOTICE`.
- What it does: turns an idea, a document, a codebase or a pull request into a
  standalone interactive diagram or a one-page explainer (one HTML file, with
  SVG/PNG/video export). `archify-pr` explains a branch or pull request and needs
  `archify` beside it.
- Needs Node 18 or newer. Check it with
  `node .claude/skills/archify/bin/archify.mjs doctor`.
- Network: the update check is off in this repo (`ARCHIFY_UPDATE_CHECK_DISABLED`
  in `.claude/settings.json`). The only other call out is to the GitHub API, and
  only when you ask for a pull request walkthrough.
- Working files go in `.archify/`, which git ignores. Diagrams worth keeping go
  in `docs/diagrams/`.
- To update: copy `archify/` and `archify-pr/` from a newer release in one pull
  request and change the version above. Don't follow the skill's own
  self-update instructions (they point at a web page that tells the agent what
  to run).
