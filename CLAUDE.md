# CLAUDE.md -- Metis Insights Agent

This file orients Claude Code to the project. Read it first, then
`PROJECT_BRIEF.md` and `ARCHITECTURE.md` before writing code.

## What this project is

A multi-agent AI system that researches, plans, drafts, and voice-checks
content for the **Insights** section of the Metis Advisory Group website
(metisag.com). It produces long-form **essays** (published about quarterly)
and short **field notes** (about monthly), in the Metis brand voice, and
promotes approved pieces into the static site as a JSON data file plus a
generated article page.

John reviews and promotes. The system does everything else.

This project is adapted from the "After Work" / kaggle-agent-capstone
pipeline. The generic engine (research -> plan -> draft -> guardrail-check ->
output -> learn) carried over; the voice, the taxonomy, the formats, and the
publishing target were rewritten for Metis.

## Who the user is

Dr. John Mansoor, Founding Partner of Metis Advisory Group. He prompts and
reviews; he is not a developer. Write code that runs cleanly the first time
and explain what to run in plain steps. He is on Windows, Python 3.14,
building locally in a venv.

## Critical voice rule

All generated content must sound like Metis, not like generic AI. Two layers,
both in `voice_profile.py`:

1. `VOICE_SYSTEM_PROMPT` -- the positive target (restrained, aphoristic,
   precise, written for leaders; names the mechanism under a behavior; does
   not moralize).
2. `ANTI_AI_TELL_PROMPT` -- the negative target (strip machine fingerprints).

The human-readable reference is `STYLE_GUIDE.md`. The voice judge scores
drafts against `REFERENCE_PASSAGES`, which are placeholder site-copy excerpts
until real samples are dropped into `voice_reference/` (see that folder's
README). The banned-phrase list and guardrails enforce the voice mechanically.

### Metis is the firm's voice, not John's -- a deliberate boundary

John's personal voice lives in the `john-voice` skill and in the After Work
project (`kaggle-agent-capstone`). Its **Part 2** (anti-AI tells: banned
machine vocabulary, contrastive negation, fragment triads) is voice-neutral
and IS applied here -- see the "Banned AI vocabulary" block in
`voice_profile.py` and `find_fragment_triads()` in `guardrails.py`.

Its **Part 1** (John's first-person clinical voice: open on a specific
moment or clinical detail, put a body in the room, end unresolved with no
call to action) is deliberately NOT applied here, and should not be added.
Metis Insights is board-facing advisory content written as the firm; the
skill itself scopes out "deliverables written in an organization's voice."
John confirmed this boundary on 2026-08-01. Do not "fix" it by merging
Part 1 into `VOICE_SYSTEM_PROMPT`.

## Hard technical constraints (inherited, still true)

1. **All source `.py` files must be pure ASCII.** Never put a raw em-dash,
   curly quote, or other non-ASCII byte in a `.py` file. Use `chr(0x2014)`
   etc. Keep `# -*- coding: utf-8 -*-` at the top of every `.py` file.
   (`.md`, `.json`, `.txt`, `.html` files may use UTF-8.)
2. **Use the official `anthropic` SDK.** Import as `import anthropic`. Every
   model call goes through `anthropic_client.generate()` -- never construct an
   `anthropic.Anthropic()` client anywhere else.
3. **Model names live in `.env`.** `ANTHROPIC_MODEL` for Scout and the voice
   judge; `ANTHROPIC_WRITER_MODEL` for the essay/field-note writers. Both
   default to `claude-opus-5`. Never hard-code model names. `check_setup.py`
   lists what a key can call. Reuse the same key as the After Work project.
4. **Claude Opus 5 rejects a `temperature` parameter** (HTTP 400), and thinks
   adaptively by default. `generate()` accepts `temperature` and
   `disable_thinking` and ignores both, so those per-content-type values no
   longer vary output -- steer tone through the prompt. The SDK retries 429s
   and 5xx itself with backoff, so do not hand-roll a retry loop
   (`LLM_CALL_PACING_SECONDS` now defaults to 0). Fail with plain-English
   messages on quota/bad-model/refusal/auth -- never a raw traceback.
5. **Never put secrets in code.** The API key is in `.env`, which is gitignored.

## The taxonomy: five Metis Pillars

The single source of truth is `pillars.py`, which mirrors
`window.METIS.PILLARS` in the metis-website repo (`site/data.js`). Every agent
imports the pillar list from there. The pillar `key` doubles as the site
filter-chip `data-topic` value. Do not redefine the pillar list anywhere else.

## How content reaches the site

There is no CMS. `content_publisher.promote_to_site()` writes an entry into
`content/insights-data.json` and generates `insights/<slug>.html` inside a
local metis-website checkout (found via `METIS_SITE_DIR`, else
`../metis-website`, else `./site_output/`). `site/insights-feed.js` in
metis-website renders that JSON into the Insights page, the home-page
spotlight and the related-reading rows.

**The site speaks as the firm.** Bylines are "Metis Advisory Group"
(`site_builder.BYLINE_NAME`), and generated pages carry no personal name,
email address or location. John asked for this on 2026-10-20; do not add a
personal byline back. `test_article_template.py` checks it.

**The Drafts tab pushes.** As of 2026-07-26 the UI has two buttons: *Publish +
push live* (write, commit, push -- metis-website auto-deploys to metisag.com
via Vercel, so this is public in ~2 minutes) and *Write files only* (stop
before pushing). `site_git.py` owns the git side. Earlier docs said this tool
never runs git; that changed at John's request, because he does not work in
git and staged files were sitting unpublished. The safety rules in
`site_git.py` are load-bearing -- stage only the generated files by explicit
path, never prompt, never raise, rebase-and-retry once on a rejected push.

**Two traps that cost a session:** the checkout is at
`C:\Projects\Metis Advisory Design System`, NOT `../metis-website`, so
`METIS_SITE_DIR` must be set or everything silently lands in `site_output/`;
and the Insights filter chips are the five pillar keys from `pillars.py`
(`self-mastery`, `strategy`, ...), not the generic demo topics the design
shipped with.

## Current state

The full pipeline is built: Scout (`agents/scout.py`), Strategist
(`agents/strategist.py`), Essay Writer (`agents/essay_writer.py`), Field Note
Writer (`agents/field_note_writer.py`), Analyst (`agents/analyst.py`), and the
Orchestrator (`agents/orchestrator.py`), all wired to a Streamlit UI
(`app.py`) and the publisher (`content_publisher.py` + `site_builder.py`).
Guardrails and the shared model client carried over unchanged in behavior.

Open follow-ups: real voice samples in `voice_reference/`; wiring real reader
analytics into `memory/engagement_data.json` (the Analyst reads it but nothing
writes it yet); an email newsletter (deferred until there is a list).

## Diagrams and explainers (archify)

`.claude/skills/archify` (and `archify-pr` for pull requests) turns an idea, a
framework, a document or this codebase into one standalone interactive HTML
diagram or one-page explainer. It is a third-party skill copied at a pinned
version: never edit it; `.claude/skills/VENDORED.md` says how to update it.
Diagrams worth keeping go in `docs/diagrams/`. A diagram is an internal working
file: anything client-facing follows the voice rule above, and nothing goes on
metisag.com without John's approval.

## Working relationship

John engages directly with critique and makes clear decisions. Honest
pushback is welcomed. Do not pad responses. Build outward -- resist
over-polishing any one step.

## John's standing preferences (remember these)

- **Claude handles all GitHub/git operations directly.** John does not want to
  interface with git, bundles, patches, or the command line for version
  control. Commit and push changes to GitHub yourself (both this repo and
  metis-website). If pushing is blocked, use `add_repo` to bring the repo into
  session scope first; do not hand John bundle/patch files to push manually
  unless there is genuinely no other option, and say so plainly if so.
- **New repos are created PRIVATE by default.** Only make a repo public if John
  explicitly asks.
- **.env values go in the file, not the terminal.** John is on Windows and is
  not a developer. When something needs configuring, tell him to edit the file
  (e.g. `notepad .env`), never to type `KEY=value` at the prompt. Explain runs
  in plain, numbered steps.
- **Drafts are editable before publishing.** The UI Drafts tab lets John revise
  a draft's text (and title) and publish the edited version directly.
