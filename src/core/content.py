"""Loads patterns and problems from the YAML files in src/content."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

import yaml

CONTENT_DIR = Path(__file__).resolve().parent.parent / "content"
LANGUAGES = ("python", "java", "cpp")
LANGUAGE_LABELS = {"python": "Python", "java": "Java", "cpp": "C++"}
BLANK = "____"

DEFAULT_TIME_OPTIONS = ["O(1)", "O(log n)", "O(n)", "O(n log n)", "O(n²)", "O(2ⁿ)"]
DEFAULT_SPACE_OPTIONS = ["O(1)", "O(log n)", "O(n)", "O(n²)"]
DATA_STRUCTURES = [
    "Hash map", "Hash set", "Array", "String", "Stack", "Queue", "Heap",
    "Linked list", "Tree", "Graph", "Recursion (call stack)",
]


@dataclass
class Pattern:
    id: str
    name: str
    icon: str
    pos: tuple[int, int]
    requires: list[str]
    summary: str
    signals: list[str]
    meaning: str
    data_structures: list[str]
    flashcards: list[dict]
    problems: list["Problem"] = field(default_factory=list)


@dataclass
class Blank:
    answer: str
    accept: list[str]

    @property
    def answers(self) -> list[str]:
        return [self.answer, *self.accept]


@dataclass
class Bug:
    find: str
    replace: str
    explain: str


@dataclass
class Problem:
    id: str
    title: str
    pattern: str
    difficulty: str
    similar: dict
    statement: str
    examples: list[dict]
    data_structure: str
    approach: list[str]
    hints: list[str]
    complexity: dict
    complexity_options: dict
    solutions: dict[str, str]
    blanks: dict[str, list[Blank]]
    bug: dict[str, Bug]
    trace: dict | None
    checks: list[dict] = field(default_factory=list)  # test cases for the Python solution
    io: dict | None = None  # how checks convert args/results (see tests/test_solutions.py)

    @property
    def leetcode_url(self) -> str | None:
        slug = (self.similar or {}).get("slug")
        return f"https://leetcode.com/problems/{slug}/" if slug else None

    def solution(self, lang: str) -> str:
        return self.solutions[lang].rstrip("\n")

    def time_options(self) -> list[str]:
        return list(self.complexity_options.get("time") or DEFAULT_TIME_OPTIONS)

    def space_options(self) -> list[str]:
        return list(self.complexity_options.get("space") or DEFAULT_SPACE_OPTIONS)

    def blanked_solution(self, lang: str) -> tuple[str, list[Blank]]:
        """Return the solution with each blank's answer replaced by ____, in order."""
        code = self.solution(lang)
        blanks = self.blanks.get(lang, [])
        pos = 0
        for blank in blanks:
            idx = code.find(blank.answer, pos)
            if idx == -1:
                idx = code.find(blank.answer)
            if idx == -1:
                raise ValueError(f"{self.id}/{lang}: blank {blank.answer!r} not in solution")
            code = code[:idx] + BLANK + code[idx + len(blank.answer):]
            pos = idx + len(BLANK)
        return code, blanks

    def buggy_solution(self, lang: str) -> tuple[list[str], int, str]:
        """Return (buggy lines, index of the bad line, the correct line stripped)."""
        bug = self.bug[lang]
        lines = self.solution(lang).split("\n")
        matches = [i for i, line in enumerate(lines) if bug.find in line]
        if len(matches) != 1:
            raise ValueError(f"{self.id}/{lang}: bug 'find' must match exactly one line")
        i = matches[0]
        correct = lines[i].strip()
        lines[i] = lines[i].replace(bug.find, bug.replace)
        return lines, i, correct


def _parse_blank(raw) -> Blank:
    if isinstance(raw, str):
        return Blank(raw, [])
    return Blank(raw["answer"], list(raw.get("accept", [])))


def _parse_problem(raw: dict) -> Problem:
    return Problem(
        id=raw["id"],
        title=raw["title"],
        pattern=raw["pattern"],
        difficulty=raw.get("difficulty", "Medium"),
        similar=raw.get("similar") or {},
        statement=raw["statement"].strip(),
        examples=raw.get("examples", []),
        data_structure=raw["data_structure"],
        approach=list(raw["approach"]),
        hints=list(raw.get("hints", [])),
        complexity=raw["complexity"],
        complexity_options=raw.get("complexity_options") or {},
        solutions=raw["solutions"],
        blanks={lang: [_parse_blank(b) for b in items] for lang, items in raw.get("blanks", {}).items()},
        bug={lang: Bug(**b) for lang, b in raw.get("bug", {}).items()},
        trace=raw.get("trace"),
        checks=list(raw.get("checks") or []),
        io=raw.get("io"),
    )


@dataclass
class Library:
    patterns: list[Pattern]

    def __post_init__(self):
        self.by_id = {p.id: p for p in self.patterns}
        self.problems = {pr.id: pr for p in self.patterns for pr in p.problems}

    def pattern(self, pattern_id: str) -> Pattern:
        return self.by_id[pattern_id]

    def problem(self, problem_id: str) -> Problem:
        return self.problems[problem_id]


def load_library(content_dir: Path = CONTENT_DIR) -> Library:
    with open(content_dir / "patterns.yaml", encoding="utf-8") as f:
        raw_patterns = yaml.safe_load(f)
    patterns = [
        Pattern(
            id=p["id"], name=p["name"], icon=p.get("icon", "CIRCLE"), pos=tuple(p["pos"]),
            requires=list(p.get("requires", [])), summary=p["summary"].strip(),
            signals=list(p.get("signals", [])), meaning=p.get("meaning", "").strip(),
            data_structures=list(p.get("data_structures", [])),
            flashcards=list(p.get("flashcards", [])),
        )
        for p in raw_patterns
    ]
    by_id = {p.id: p for p in patterns}
    for path in sorted((content_dir / "problems").glob("*.yaml")):
        with open(path, encoding="utf-8") as f:
            for raw in yaml.safe_load(f) or []:
                problem = _parse_problem(raw)
                by_id[problem.pattern].problems.append(problem)
    return Library(patterns)
