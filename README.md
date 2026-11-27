# PatternPath

Interview-prep trainer for CS students: learn to **recognise patterns** in coding-interview
problems through a skill-tree map, quizzes, flashcards, fill-in-the-blanks, spot-the-bug and
animated walkthroughs, in Python, Java and C++. Full solves happen on LeetCode itself.

Built with Python + [Flet](https://flet.dev), so one codebase runs on desktop, mobile and web.

## Run it

```powershell
cd PatternPath
.venv\Scripts\Activate.ps1
flet run src\main.py              # desktop window
flet run --web -p 8550 src\main.py  # in the browser
flet run --android src\main.py    # on your phone via the Flet app (scan the QR code)
```

First-time setup on a new machine:

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
```

## Test

```powershell
.venv\Scripts\python -m pytest -q
```

The tests also validate **every problem file**: blanks must exist in the solution, the bug must
match exactly one line, trace frames must be in range, and so on. They also **run every Python
solution** against the `checks` test cases in its problem file. Run them after adding content.

## Layout

| Path | What |
|---|---|
| `src/core/` | Content loading, answer checking, progress/XP, unlock rules (no UI) |
| `src/content/patterns.yaml` | The 12 patterns: guides, signals, flashcards, map positions |
| `src/content/problems/` | Original problems, one YAML file per pattern |
| `src/ui/` | Flet screens and practice-mode panels |
| `docs/PLAN.md` | Decisions, copyright policy, roadmap |
| `docs/CONTENT_GUIDE.md` | How to add problems safely |

Progress is saved to `progress.json` in the app's storage folder. With `flet run` that's
`src\.flet\storage\data\` (git-ignored); a packaged app uses its own data folder. If neither is
set, it falls back to `%USERPROFILE%\.patternpath\`. Delete the file to start over.
