# AGENTS.md

Instructions for AI coding assistants working in this repo (Claude Code, Codex, opencode, Cursor, ...).

## Read first
1. `CONTRIBUTING.md`: setup, inputs, workflow, rules.
2. `ARCHITECTURE.md`: what lives where, how the mod runs in the game, the build flow.
3. `notes/porting-guide.md`: how a monster port is done, with lessons from each port. Read it before touching a
   port. Its "ground rules" are the project's working rules.
4. The monster's own `monsters/<game>/<name>/notes/` before changing that monster.

## Hard rules
- **Never commit, paste or print game data**: ROM / RomFS bytes, converted assets, `monsters/*/*/gen/`, 4U / GU text
  tables, anything under `dump/`. Add files by explicit path; never `git add -A`, `git add .` or `git add -f`.
- **Never read, print or commit keys or credentials** (`prod.keys`, `title.keys`, anything in Ryujinx `system/`,
  `ryuroot/`, `*.env`).
- **IDs in `allocations.toml` never move** once shipped; new IDs only grow. Run `python3 tools/alloc.py` after editing
  it.
- **Faithful to the source game** (`game` in the package's `package.toml`): don't call a behaviour "4U" or "3U"
  without tracing it in that game's code (4U: `dump/4u/mh4u.asm`; 3U: `dump/3u/3ds/mh3u.asm`, `tools/dis4u.py [--3u]`,
  and the Wii U version's `dump/3u/wiiu/ghidra`).
  Mark findings as confirmed, strong or guess.
- **Additions only**: never replace a GU monster, quest or item.
- Don't silently change shipped output: `python3 tools/release.py` and byte comparisons against the last release
  show what a change does.

## Working
- Environment: `source .venv/bin/activate`, then `python3 tools/doctor.py` must be all "ok". GU inputs come from
  `tools/paths.py` (`GU_EXEFS`, `GU_ROMFS`, `GU_CODE`), and the GU readers are in `tools/gulib/`.
- Build one monster: `python3 monsters/<game>/<name>/build.py [STEP ...]`, then the module: `python3 module/build.py`. Step
  logs go to `dump/build_logs/<name>/`.
- The build runs on Linux and Windows: no shell scripts or Unix-only commands in it (a new step goes in the monster's
  `build.py`, through `tools/steps.py`), paths through `os.path`, and new text files opened with `encoding='utf-8'`.
- In-game tests need a human tester. After the run, read the Ryujinx log (Gogmazios:
  `monsters/4u/gogmazios/tools/gogreport.py`) and ask the tester only about what a log can't show (visuals, sound).
- Releases are the maintainer's (`CONTRIBUTING.md`, Releases): one release on this repository (the installer and the
  mod's zip), left as a draft for the maintainer.

## Commits
- Subject: `<Monster or area>: <what changed>`, lowercase after the colon, no full stop, about 50 to 72 characters,
  saying what is different now, with the issue or PR as `(#N)` at its end. Details go in the body, not the subject.
- Body, after a blank line: prose wrapped at 72 columns, in this order: the problem (the symptom, who saw it, its
  cause with the evidence: addresses, log lines, measurements), what the change does now, and how it was checked
  (quest and platform, a tool's output, or "untested in game"), with any switch that turns it off. `- ` bullets only
  for separate changes in one commit. A trivial change is a subject alone. Example: `CONTRIBUTING.md`, Workflow.

## PRs and issues
- Every PR and issue has a **Human note**: written by the person who submits it, never by an AI. Don't write, draft
  or pre-fill it; leave it to that person.
- Everything you write for a PR or an issue (description, analysis, test summary) goes under its own **AI notes**
  heading, and nowhere else.
- `.github/workflows/human_note.yml` checks each PR and issue when it is opened and each time its description is
  edited, and comments when the Human note is missing or empty.
