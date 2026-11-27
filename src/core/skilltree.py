"""Skill-tree unlock rules."""

from __future__ import annotations

UNLOCK_THRESHOLD = 0.5  # prerequisite mastery needed to unlock the next pattern


def is_unlocked(pattern, library, progress) -> bool:
    return all(
        progress.pattern_mastery(library.pattern(req)) >= UNLOCK_THRESHOLD
        for req in pattern.requires
    )


def node_state(pattern, library, progress) -> str:
    """One of: locked, empty (unlocked but no content yet), started, mastered, open."""
    if not is_unlocked(pattern, library, progress):
        return "locked"
    if not pattern.problems:
        return "empty"
    mastery = progress.pattern_mastery(pattern)
    if mastery >= 1.0:
        return "mastered"
    return "started" if mastery > 0 else "open"


def unlocked_patterns(library, progress) -> list:
    return [p for p in library.patterns if is_unlocked(p, library, progress)]
