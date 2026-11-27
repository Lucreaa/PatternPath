"""Runs every Python reference solution against the `checks` in its problem file.

Optional `io` on a problem converts arguments/results:
  args:    plain | linked | tree | cycle | grid   (one entry per argument)
  returns: plain | linked | tree | sorted | sorted_nested
"""

import copy
import re
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from core.content import load_library  # noqa: E402

LIB = load_library()


class ListNode:
    def __init__(self, val=0, next=None):
        self.val = val
        self.next = next


class TreeNode:
    def __init__(self, val=0, left=None, right=None):
        self.val = val
        self.left = left
        self.right = right


def to_linked(values):
    dummy = tail = ListNode()
    for v in values:
        tail.next = ListNode(v)
        tail = tail.next
    return dummy.next


def from_linked(node):
    out = []
    while node:
        out.append(node.val)
        node = node.next
        if len(out) > 10_000:
            raise AssertionError("result list has a cycle")
    return out


def to_cycle(spec):
    head = to_linked(spec["vals"])
    if spec["pos"] >= 0:
        nodes, node = [], head
        while node:
            nodes.append(node)
            node = node.next
        nodes[-1].next = nodes[spec["pos"]]
    return head


def to_tree(values):
    if not values:
        return None
    nodes = [TreeNode(v) if v is not None else None for v in values]
    kids = iter(nodes[1:])
    for node in nodes:
        if node is None:
            continue
        node.left = next(kids, None)
        node.right = next(kids, None)
    return nodes[0]


def from_tree(root):
    out, queue = [], [root]
    while queue:
        node = queue.pop(0)
        out.append(node.val if node else None)
        if node:
            queue += [node.left, node.right]
    while out and out[-1] is None:
        out.pop()
    return out


ARG = {
    "plain": lambda v: v,
    "linked": to_linked,
    "tree": to_tree,
    "cycle": to_cycle,
    "grid": lambda rows: [list(r) if isinstance(r, str) else r for r in rows],
}
RET = {
    "plain": lambda v: v,
    "linked": from_linked,
    "tree": from_tree,
    "sorted": lambda v: sorted(v),
    "sorted_nested": lambda v: sorted(sorted(x) for x in v),
}

CASES = [p for p in LIB.problems.values() if p.checks]


def load_function(problem):
    namespace = {"ListNode": ListNode, "TreeNode": TreeNode}
    code = problem.solution("python")
    exec(compile(code, f"<{problem.id}>", "exec"), namespace)
    name = re.search(r"^def (\w+)", code, re.M).group(1)
    return namespace[name]


def test_every_problem_has_checks():
    missing = [p.id for p in LIB.problems.values() if not p.checks]
    assert not missing, f"problems without checks: {missing}"


@pytest.mark.parametrize("problem", CASES, ids=lambda p: p.id)
def test_python_solution(problem):
    fn = load_function(problem)
    io = problem.io or {}
    for check in problem.checks:
        raw = copy.deepcopy(check["args"])
        kinds = io.get("args") or ["plain"] * len(raw)
        args = [ARG[k](a) for k, a in zip(kinds, raw)]
        to_out = RET[io.get("returns", "plain")]
        got = to_out(fn(*args))
        expected = check["expect"]
        if io.get("returns") in ("sorted", "sorted_nested"):
            expected = to_out(expected)
        assert got == expected, f"{problem.id}{tuple(check['args'])}: got {got}, expected {expected}"
