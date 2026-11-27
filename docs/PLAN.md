# PatternPath: project plan

A cross-platform (desktop + mobile) app that trains computer-science students for
coding interviews by teaching **pattern recognition**, not just raw problem solving.

> Working name: **PatternPath**. It's easy to rename later; just avoid "LeetCode" in the name
> (it's a trademark).

## Decisions so far

| Topic | Decision |
|---|---|
| Audience | You and other CS students preparing for coding interviews |
| Goal | Interview prep + general coding skill |
| Languages taught | Python, Java, C++ (more later) |
| App built with | **Python + [Flet](https://flet.dev)**: one codebase builds Windows/macOS desktop, Android, iOS and web |
| Online/offline | Online-only is fine (v1 keeps progress locally so it also works without a server) |
| Answer checking | No code execution. Answers are checked by **normalised text match** against accepted answers |
| Full solves | Done on LeetCode itself. We link to the equivalent problem and the user marks it solved |
| AI | Not in the app for v1. Content is AI-drafted offline, then reviewed. Live AI help could be added later |
| Progression | Skill-tree map. Patterns unlock when prerequisites reach 50% mastery |
| Social | Accounts, friends, leaderboards in **phase 2** |

## Copyright policy for content

1. **Never copy** LeetCode problem text, examples, constraints, test cases, hints, editorials or images.
2. Every problem has an **original title, story, wording and examples**. The underlying algorithmic
   *idea* (e.g. "find a pair that sums to a target") is not copyrightable.
3. Each problem may carry a `similar` link (number + URL slug) so users can do the full solve on
   LeetCode. Linking is fine; copying is not.
4. Don't use LeetCode's logo, colours or name in a way that implies affiliation.
5. Before release on an app store, get a quick legal sanity check (many universities offer free
   student legal clinics).

See `docs/CONTENT_GUIDE.md` for the authoring checklist.

## Practice modes

| Mode | What the user does | Mobile? |
|---|---|---|
| Identify pattern | Read the problem and pick the pattern | Yes |
| Pick data structure | Choose the key data structure | Yes |
| Build the approach | Put shuffled solution steps in the right order | Yes |
| Complexity | Pick Big-O time and space | Yes |
| Fill in the blanks | Type missing pieces of a solution (text-matched) | Desktop-first |
| Spot the bug | Find the broken line, then type the fix | Desktop-first |
| Walkthrough | Animated step-by-step trace of the algorithm + code typing out | Both |
| Full solve | Staged hints, then a link to solve it on LeetCode, then self-report | Desktop |
| Flashcards | Pattern cues ↔ what they mean | Mobile-first |
| Quick quiz | Random mix of identify / complexity questions | Mobile-first |

## Architecture

```
src/
  main.py              Flet entry point
  core/                Pure Python, no UI, unit-tested
    content.py         Loads + validates YAML content
    checking.py        Answer normalisation and matching
    progress.py        XP, levels, streaks, mastery, persistence
    skilltree.py       Unlock rules
  content/
    patterns.yaml      12 patterns: guide, signals, flashcards, prerequisites, map position
    problems/*.yaml    Original problems, one file per pattern
  ui/                  Flet screens
tests/                 pytest for core + content validation
```

The core layer has no UI dependencies, so the phase 2 backend can reuse it.

## Roadmap

**Phase 1: playable prototype (this build)**
- [x] Content schema + 12 pattern guides + skill tree
- [x] 9 starter problems (Arrays & Hashing, Two Pointers, Sliding Window) in all 3 languages
- [x] All practice modes, local progress, XP/levels/streaks
- [x] 27 more problems: 3 for each of the remaining 9 patterns (36 total)
- [ ] Bundle the code font in `src/assets` instead of loading it from GitHub
- [ ] Set up a C++ compiler and compile-check the C++ solutions (Python is tested; Java compiled and run)

**Phase 2: accounts and social**
- Backend: Supabase (hosted Postgres + auth, generous free tier) *or* a small FastAPI server.
  You'll need to create the Supabase project yourself.
- Sign-up / login, cloud-synced progress
- Friends (add by username), weekly XP leaderboard, friends leaderboard

**Phase 3: polish and release**
- Sound, richer animations, achievements
- Package with `flet build apk` / `flet build ipa` / `flet build windows`
- Test with friends (TestFlight / Play internal testing)
- Privacy policy, app store listings, legal check

**Later ideas:** AI hint tutor, more languages, spaced repetition scheduling, timed mock interviews.
