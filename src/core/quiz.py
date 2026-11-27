"""Multiple-choice question generation, shared by problem modes and the quick quiz."""

from __future__ import annotations

import random
from dataclasses import dataclass

from .content import DATA_STRUCTURES


@dataclass
class Question:
    problem_id: str
    mode: str
    prompt: str
    options: list[str]
    answer: str
    explanation: str


def _options(answer: str, pool: list[str], n: int, rng: random.Random) -> list[str]:
    distractors = [o for o in dict.fromkeys(pool) if o != answer]
    picked = rng.sample(distractors, min(n - 1, len(distractors))) + [answer]
    rng.shuffle(picked)
    return picked


def identify_question(problem, library, rng: random.Random | None = None) -> Question:
    rng = rng or random.Random()
    pattern = library.pattern(problem.pattern)
    names = [p.name for p in library.patterns]
    return Question(
        problem.id, "identify",
        "Which pattern fits this problem best?",
        _options(pattern.name, names, 4, rng), pattern.name,
        f"Signals for {pattern.name}: " + "; ".join(pattern.signals[:2]),
    )


def structure_question(problem, library, rng: random.Random | None = None) -> Question:
    rng = rng or random.Random()
    return Question(
        problem.id, "structure",
        "Which data structure is the key to an efficient solution?",
        _options(problem.data_structure, DATA_STRUCTURES, 4, rng), problem.data_structure,
        library.pattern(problem.pattern).meaning,
    )


def complexity_questions(problem, rng: random.Random | None = None) -> list[Question]:
    rng = rng or random.Random()
    t, s = problem.complexity["time"], problem.complexity["space"]
    return [
        Question(problem.id, "complexity", "Time complexity of the optimal solution?",
                 _options(t, problem.time_options(), 4, rng), t, f"Time {t}, space {s}."),
        Question(problem.id, "complexity", "Extra space used by the optimal solution?",
                 _options(s, problem.space_options(), 4, rng), s, f"Time {t}, space {s}."),
    ]


def quick_quiz(library, patterns, count: int = 10, rng: random.Random | None = None) -> list[Question]:
    rng = rng or random.Random()
    problems = [pr for p in patterns for pr in p.problems]
    questions: list[Question] = []
    for _ in range(count * 3):
        if not problems or len(questions) >= count:
            break
        problem = rng.choice(problems)
        kind = rng.choice(["identify", "structure", "complexity"])
        if kind == "identify":
            q = identify_question(problem, library, rng)
        elif kind == "structure":
            q = structure_question(problem, library, rng)
        else:
            q = rng.choice(complexity_questions(problem, rng))
        questions.append(q)
    return questions
