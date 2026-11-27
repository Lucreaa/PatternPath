"""User progress: XP, levels, streaks, per-problem completion. Stored as local JSON.

Phase 2 will sync this to the backend; keep the shape JSON-serialisable.
"""

from __future__ import annotations

import json
import os
from dataclasses import asdict, dataclass, field
from datetime import date, timedelta
from pathlib import Path

# Modes that count towards mastery, with the XP each awards on first completion.
MODE_XP = {
    "identify": 10,
    "structure": 10,
    "approach": 15,
    "complexity": 10,
    "fill": 20,
    "bug": 20,
    "solve": 40,
}
MODE_LABELS = {
    "identify": "Identify pattern",
    "structure": "Pick data structure",
    "approach": "Build the approach",
    "complexity": "Complexity",
    "fill": "Fill in the blanks",
    "bug": "Spot the bug",
    "solve": "Full solve",
}
REPLAY_XP = 2
XP_PER_LEVEL = 100


def default_store_path() -> Path:
    # Flet sets FLET_APP_STORAGE_DATA for packaged desktop/mobile apps.
    base = os.environ.get("FLET_APP_STORAGE_DATA")
    root = Path(base) if base else Path.home() / ".patternpath"
    return root / "progress.json"


@dataclass
class Progress:
    xp: int = 0
    streak: int = 0
    last_active: str | None = None
    completed: dict[str, list[str]] = field(default_factory=dict)
    language: str = "python"
    path: Path | None = field(default=None, repr=False, compare=False)

    # ---- persistence -------------------------------------------------------
    @classmethod
    def load(cls, path: Path | None = None) -> "Progress":
        path = path or default_store_path()
        data = {}
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            pass
        known = {k: v for k, v in data.items() if k in cls.__dataclass_fields__ and k != "path"}
        progress = cls(**known)
        progress.path = path
        return progress

    def save(self) -> None:
        if not self.path:
            return
        self.path.parent.mkdir(parents=True, exist_ok=True)
        data = asdict(self)
        data.pop("path", None)
        self.path.write_text(json.dumps(data, indent=2), encoding="utf-8")

    # ---- derived -----------------------------------------------------------
    @property
    def level(self) -> int:
        return self.xp // XP_PER_LEVEL + 1

    @property
    def level_progress(self) -> float:
        return (self.xp % XP_PER_LEVEL) / XP_PER_LEVEL

    def is_done(self, problem_id: str, mode: str) -> bool:
        return mode in self.completed.get(problem_id, [])

    def problem_mastery(self, problem_id: str) -> float:
        done = [m for m in self.completed.get(problem_id, []) if m in MODE_XP]
        return len(done) / len(MODE_XP)

    def pattern_mastery(self, pattern) -> float:
        if not pattern.problems:
            return 0.0
        return sum(self.problem_mastery(p.id) for p in pattern.problems) / len(pattern.problems)

    # ---- updates -----------------------------------------------------------
    def touch_streak(self, today: date | None = None) -> None:
        today = today or date.today()
        last = date.fromisoformat(self.last_active) if self.last_active else None
        if last == today:
            return
        self.streak = self.streak + 1 if last == today - timedelta(days=1) else 1
        self.last_active = today.isoformat()

    def record(self, problem_id: str, mode: str, used_help: bool = False, today: date | None = None) -> int:
        """Mark a mode complete and return the XP earned."""
        self.touch_streak(today)
        done = self.completed.setdefault(problem_id, [])
        if mode in done:
            gained = REPLAY_XP
        else:
            done.append(mode)
            gained = MODE_XP.get(mode, 5)
            if used_help:
                gained //= 2
        self.xp += gained
        self.save()
        return gained

    def add_xp(self, amount: int) -> None:
        self.touch_streak()
        self.xp += amount
        self.save()
