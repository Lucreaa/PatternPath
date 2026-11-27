# Adding problems

Problems live in `src/content/problems/<pattern_id>.yaml`. Copy an existing entry as a template.

## Originality checklist (copyright)

Before adding a problem, confirm **all** of these:

- [ ] Title is your own (not the LeetCode title)
- [ ] Statement is written from scratch with a different story/framing. Don't paraphrase sentence-by-sentence
- [ ] Examples use different numbers from the LeetCode examples
- [ ] Hints, approach steps and explanations are your own words
- [ ] Solutions are written fresh (standard algorithms are fine; don't paste editorial code)
- [ ] `similar` only stores the LeetCode problem number and URL slug (a link, not content)

## Generating drafts with AI

You can ask Claude to draft new problems. A good prompt:

> Write a PatternPath problem entry in YAML for the `<pattern>` pattern that teaches the same
> technique as LeetCode #<n>, following the schema in `src/content/problems/two_pointers.yaml`.
> Use an original title, story and examples; do not reuse LeetCode's wording or examples.
> Include Python, Java and C++ solutions, blanks, a one-line bug per language and a trace.

Then **review it yourself**: check the solutions are correct, and run `pytest` to validate it.

## Field reference

| Field | Notes |
|---|---|
| `id` | Unique snake_case id |
| `pattern` | Must match an id in `patterns.yaml` |
| `difficulty` | Easy / Medium / Hard |
| `similar` | `{number, slug}`; slug is the LeetCode URL part |
| `data_structure` | Should be one of `DATA_STRUCTURES` in `core/content.py` |
| `approach` | 4–6 steps in the correct order (shuffled in the app) |
| `hints` | 3 hints, from vague to specific |
| `complexity` | `{time, space}`; add `complexity_options` if the answer isn't in the defaults |
| `solutions` | `python`, `java`, `cpp` |
| `blanks` | Per language: exact substrings of the solution, in order. Use `{answer, accept: [...]}` for alternatives |
| `bug` | Per language: `{find, replace, explain}`; `find` must match exactly one line |
| `trace` | `array` + `frames` (`step` = approach index, `pointers`, `vars`, `highlight`, `note`) |
| `checks` | Test cases for the Python solution: `{args: [...], expect: ...}`. Include the examples plus an edge case |
| `io` | Only when args/results aren't plain values. `args: [linked \| tree \| cycle \| grid \| plain, ...]`, `returns: linked \| tree \| sorted \| sorted_nested` |

Trees use level order with `null` for missing children (`[5, 3, null, 7]`). A `cycle` arg is
`{vals: [...], pos: i}` where the last node points back to index `i` (`-1` means no loop).

Answer checking ignores spacing around symbols (`a+b` = `a + b`) and, in Python, quote style.
Everything else must match exactly.
