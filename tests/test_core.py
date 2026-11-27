import random
import sys
from datetime import date
from pathlib import Path

import flet as ft
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from core.checking import matches, normalize  # noqa: E402
from core.content import BLANK, LANGUAGES, load_library  # noqa: E402
from core.progress import Progress  # noqa: E402
from core.quiz import complexity_questions, identify_question, quick_quiz  # noqa: E402
from core.skilltree import is_unlocked, node_state  # noqa: E402

LIB = load_library()
PROBLEMS = list(LIB.problems.values())


# ---- content validation (runs on every problem, so new content is checked too) ----

def test_pattern_graph_is_valid():
    ids = {p.id for p in LIB.patterns}
    for p in LIB.patterns:
        assert set(p.requires) <= ids, p.id
        assert hasattr(ft.Icons, p.icon), f"unknown icon {p.icon}"
    assert any(not p.requires for p in LIB.patterns)


@pytest.mark.parametrize("problem", PROBLEMS, ids=lambda p: p.id)
def test_problem_is_complete(problem):
    assert problem.data_structure
    assert len(problem.approach) >= 3
    assert problem.leetcode_url
    assert problem.complexity["time"] in problem.time_options()
    assert problem.complexity["space"] in problem.space_options()
    for lang in LANGUAGES:
        assert lang in problem.solutions, lang
        code, blanks = problem.blanked_solution(lang)
        assert blanks and code.count(BLANK) == len(blanks)
        lines, idx, correct = problem.buggy_solution(lang)
        assert lines[idx].strip() != correct
    if problem.trace:
        n = len(problem.trace["array"])
        for frame in problem.trace["frames"]:
            assert 0 <= frame["step"] < len(problem.approach)
            assert all(0 <= i < n for i in frame.get("pointers", {}).values())


# ---- answer checking ----

@pytest.mark.parametrize("user,expected,lang", [
    ("seen[price]=i", "seen[price] = i", "python"),
    ("  target -  price ", "target - price", "python"),
    ("''.join(sorted(word))", '"".join(sorted(word))', "python"),
    ("left+=1", "left += 1", "python"),
    ("seen.put( prices[i] , i );", "seen.put(prices[i], i);", "java"),
])
def test_matches_accepts_formatting_differences(user, expected, lang):
    assert matches(user, expected, lang)


def test_matches_rejects_wrong_code():
    assert not matches("seen[i] = price", "seen[price] = i", "python")
    assert not matches("returnTrue", "return True", "python")
    assert not matches("", "x")
    assert normalize("return  True") == "return True"


# ---- progress and unlocking ----

def test_xp_streak_and_unlocking(tmp_path):
    prog = Progress.load(tmp_path / "p.json")
    arrays = LIB.pattern("arrays_hashing")
    two_ptr = LIB.pattern("two_pointers")
    assert is_unlocked(arrays, LIB, prog)
    assert not is_unlocked(two_ptr, LIB, prog)

    assert prog.record("gift_card_pair", "identify", today=date(2026, 1, 1)) == 10
    assert prog.record("gift_card_pair", "identify", today=date(2026, 1, 2)) == 2
    assert prog.record("gift_card_pair", "fill", used_help=True, today=date(2026, 1, 2)) == 10
    assert prog.streak == 2

    for pr in arrays.problems:
        for mode in ("identify", "structure", "approach", "complexity"):
            prog.record(pr.id, mode)
    assert prog.pattern_mastery(arrays) >= 0.5
    assert is_unlocked(two_ptr, LIB, prog)
    assert node_state(LIB.pattern("stack"), LIB, prog) == "open"
    assert node_state(LIB.pattern("trees"), LIB, prog) == "locked"

    reloaded = Progress.load(tmp_path / "p.json")
    assert reloaded.xp == prog.xp and reloaded.completed == prog.completed


def test_quiz_generation():
    rng = random.Random(1)
    problem = LIB.problem("unique_streak")
    q = identify_question(problem, LIB, rng)
    assert q.answer == "Sliding Window" and q.answer in q.options and len(q.options) == 4
    for cq in complexity_questions(problem, rng):
        assert cq.answer in cq.options
    assert len(quick_quiz(LIB, LIB.patterns, 8, rng)) == 8
