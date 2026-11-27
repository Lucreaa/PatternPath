"""Top-level screens. Each returns a list of controls for the app body."""

from __future__ import annotations

import random

import flet as ft
import flet.canvas as cv

from core.progress import MODE_LABELS, MODE_XP
from core.quiz import quick_quiz
from core.skilltree import UNLOCK_THRESHOLD, node_state, unlocked_patterns

from . import modes, theme

STATE_COLORS = {
    "locked": ft.Colors.GREY_700,
    "empty": ft.Colors.BLUE_GREY_400,
    "open": theme.ACCENT,
    "started": theme.WARN,
    "mastered": theme.GOOD,
}
PROBLEM_MODES = ["identify", "structure", "approach", "complexity", "walkthrough", "fill", "bug", "solve"]


# ---- skill-tree map ---------------------------------------------------------

def map_screen(app) -> list[ft.Control]:
    lib, prog = app.library, app.progress
    cols = max(p.pos[0] for p in lib.patterns) + 1
    rows = max(p.pos[1] for p in lib.patterns) + 1
    avail = min(app.width - (24 if app.is_narrow else 56), 860)
    col_w = avail / cols
    row_h = 118 if app.is_narrow else 130
    node = 54 if app.is_narrow else 64
    center = {p.id: (col_w * (p.pos[0] + 0.5), row_h * p.pos[1] + node / 2 + 8) for p in lib.patterns}
    states = {p.id: node_state(p, lib, prog) for p in lib.patterns}

    lines = []
    for p in lib.patterns:
        for req in p.requires:
            (x1, y1), (x2, y2) = center[req], center[p.id]
            lit = states[p.id] != "locked"
            lines.append(cv.Line(x1, y1, x2, y2, paint=ft.Paint(
                color=ft.Colors.with_opacity(0.8 if lit else 0.25, theme.ACCENT if lit else ft.Colors.GREY),
                stroke_width=3)))

    nodes = []
    for p in lib.patterns:
        state = states[p.id]
        color = STATE_COLORS[state]
        mastery = prog.pattern_mastery(p)
        cx, cy = center[p.id]
        icon = ft.Icons.LOCK if state == "locked" else getattr(ft.Icons, p.icon)
        nodes.append(ft.Container(
            ft.Column([
                ft.Stack([
                    ft.Container(ft.Icon(icon, color=color, size=node * 0.45), width=node, height=node,
                                 alignment=ft.Alignment.CENTER, border_radius=node / 2,
                                 bgcolor=ft.Colors.with_opacity(0.18, color)),
                    ft.ProgressRing(value=mastery, width=node, height=node, stroke_width=4, color=color,
                                    bgcolor=ft.Colors.with_opacity(0.15, color)),
                ], width=node, height=node),
                ft.Text(p.name, size=10 if app.is_narrow else 12, text_align=ft.TextAlign.CENTER,
                        max_lines=2, weight=ft.FontWeight.W_600,
                        color=theme.MUTED if state == "locked" else None),
            ], spacing=4, horizontal_alignment=ft.CrossAxisAlignment.CENTER, tight=True),
            left=cx - col_w / 2, top=cy - node / 2, width=col_w,
            on_click=lambda e, pid=p.id: open_pattern(app, pid),
            tooltip=f"{p.name}: {int(mastery * 100)}% mastered",
        ))

    height = row_h * rows
    tree = ft.Stack([cv.Canvas(lines, width=avail, height=height), *nodes], width=avail, height=height)

    suggestion = next((p for p in lib.patterns if states[p.id] in ("open", "started")), None)
    legend = ft.Row([
        ft.Row([ft.Container(width=10, height=10, border_radius=5, bgcolor=c), ft.Text(s.title(), size=11)],
               spacing=4, tight=True)
        for s, c in STATE_COLORS.items()
    ], wrap=True, spacing=12)
    intro = theme.card(
        theme.heading("Your skill map"),
        ft.Text(f"Reach {int(UNLOCK_THRESHOLD * 100)}% mastery in a pattern to unlock the next ones."
                + (f"  Up next: {suggestion.name}." if suggestion else "")),
        legend,
    )
    return [intro, ft.Row([tree], alignment=ft.MainAxisAlignment.CENTER)]


def open_pattern(app, pattern_id: str) -> None:
    pattern = app.library.pattern(pattern_id)
    if node_state(pattern, app.library, app.progress) == "locked":
        names = ", ".join(app.library.pattern(r).name for r in pattern.requires)
        app.toast(f"Locked. Reach {int(UNLOCK_THRESHOLD * 100)}% in: {names}")
        return
    app.go(pattern_screen, pattern_id)


# ---- pattern guide + problem list -------------------------------------------

def pattern_screen(app, pattern_id: str) -> list[ft.Control]:
    p = app.library.pattern(pattern_id)
    prog = app.progress
    guide = theme.card(
        ft.Row([ft.Icon(getattr(ft.Icons, p.icon), color=theme.ACCENT, size=30), theme.heading(p.name, 24)]),
        ft.Text(p.summary, size=15),
        ft.Text("How to spot it", weight=ft.FontWeight.BOLD, color=theme.ACCENT),
        *[ft.Text(f"•  {s}") for s in p.signals],
        ft.Text("What it means for your approach", weight=ft.FontWeight.BOLD, color=theme.ACCENT),
        ft.Text(p.meaning),
        ft.Row([theme.pill(ds, theme.ACCENT) for ds in p.data_structures], wrap=True),
        ft.Row([
            ft.OutlinedButton("Flashcards", icon=ft.Icons.STYLE,
                              on_click=lambda e: app.go(flashcards_screen, pattern_id)),
        ]),
    )
    items: list[ft.Control] = [guide, theme.heading("Problems", 18)]
    if not p.problems:
        items.append(theme.card(ft.Text("Problems for this pattern are coming soon. "
                                         "The guide and flashcards are ready to use.")))
    for pr in p.problems:
        mastery = prog.problem_mastery(pr.id)
        done = sum(1 for m in MODE_XP if prog.is_done(pr.id, m))
        items.append(ft.Container(
            ft.Row([
                ft.Icon(ft.Icons.CHECK_CIRCLE if mastery >= 1 else ft.Icons.RADIO_BUTTON_UNCHECKED,
                        color=theme.GOOD if mastery >= 1 else theme.MUTED),
                ft.Column([
                    ft.Row([ft.Text(pr.title, size=16, weight=ft.FontWeight.W_600),
                            theme.pill(pr.difficulty, theme.DIFFICULTY_COLORS.get(pr.difficulty, theme.MUTED))],
                           wrap=True),
                    ft.ProgressBar(value=mastery, bar_height=5, border_radius=3, color=theme.ACCENT),
                    ft.Text(f"{done}/{len(MODE_XP)} modes complete", size=12, color=theme.MUTED),
                ], expand=True, spacing=4),
                ft.Icon(ft.Icons.CHEVRON_RIGHT),
            ]),
            padding=14, border_radius=12, bgcolor=theme.CARD_BG, ink=True,
            on_click=lambda e, pid=pr.id: app.go(problem_screen, pid, None),
        ))
    return items


# ---- problem + practice modes -----------------------------------------------

def problem_screen(app, problem_id: str, mode: str | None) -> list[ft.Control]:
    pr = app.library.problem(problem_id)
    prog = app.progress
    if mode is None:
        mode = next((m for m in PROBLEM_MODES if m in MODE_XP and not prog.is_done(pr.id, m)), "identify")

    chip_row = ft.Row(wrap=True, spacing=6, run_spacing=6)
    panel = theme.card()

    def select(m, update=True):
        # Swap the panel in place so the scroll position is kept.
        app.stack[-1] = (problem_screen, (problem_id, m))
        chip_row.controls = []
        for mm in PROBLEM_MODES:
            done = prog.is_done(pr.id, mm)
            chip_row.controls.append(ft.Chip(
                label=MODE_LABELS.get(mm, "Walkthrough"), selected=mm == m, show_checkmark=False,
                on_select=lambda e, mm=mm: select(mm),
                leading=ft.Icon(ft.Icons.CHECK if done else modes.MODE_ICONS[mm], size=16,
                                color=theme.GOOD if done else None),
            ))
        panel.content.controls = [modes.build(app, pr, m)]
        if update:
            app.page.update()

    examples = [
        ft.Column([
            theme.mono(f"Input:  {ex['input']}"),
            theme.mono(f"Output: {ex['output']}"),
            *([ft.Text(ex["explain"], size=12, color=theme.MUTED)] if ex.get("explain") else []),
        ], spacing=2)
        for ex in pr.examples
    ]
    statement = theme.card(
        ft.Row([theme.heading(pr.title, 22),
                theme.pill(pr.difficulty, theme.DIFFICULTY_COLORS.get(pr.difficulty, theme.MUTED))], wrap=True),
        ft.Markdown(pr.statement, extension_set=ft.MarkdownExtensionSet.GITHUB_WEB),
        ft.Container(ft.Column(examples, spacing=10), bgcolor=theme.CODE_BG, padding=12, border_radius=10),
    )
    select(mode, update=False)
    return [statement, chip_row, panel]


# ---- quick quiz (mobile-friendly) -------------------------------------------

def quiz_screen(app) -> list[ft.Control]:
    patterns = [p for p in unlocked_patterns(app.library, app.progress) if p.problems]
    holder = ft.Column(spacing=14)
    state = {"questions": [], "i": 0, "score": 0}

    def start(e=None):
        state.update(questions=quick_quiz(app.library, patterns, 10), i=0, score=0)
        show()

    def show():
        qs, i = state["questions"], state["i"]
        if i >= len(qs):
            gained = state["score"] * 3
            app.progress.add_xp(gained)
            app.update_stats()
            holder.controls = [theme.card(
                theme.heading("Quiz complete!"),
                ft.Text(f"You scored {state['score']} / {len(qs)}  (+{gained} XP)", size=16),
                ft.FilledButton("Play again", icon=ft.Icons.REPLAY, on_click=start),
            )]
            app.page.update()
            return
        q = qs[i]
        pr = app.library.problem(q.problem_id)
        next_btn = ft.FilledButton("Next", icon=ft.Icons.ARROW_FORWARD, visible=False,
                                   on_click=lambda e: advance())
        answered = {"first": True}

        def on_result(ok, first_try):
            if ok:
                if first_try:
                    state["score"] += 1
                    if not app.progress.is_done(pr.id, q.mode):
                        app.progress.record(pr.id, q.mode)
                next_btn.visible = True
            answered["first"] = False

        holder.controls = [
            ft.Row([ft.Text(f"Question {i + 1} / {len(qs)}", color=theme.MUTED),
                    ft.Text(f"Score {state['score']}", color=theme.ACCENT)],
                   alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
            ft.ProgressBar(value=i / len(qs), bar_height=5, border_radius=3, color=theme.ACCENT),
            theme.card(ft.Text(pr.title, size=17, weight=ft.FontWeight.BOLD), ft.Markdown(pr.statement)),
            modes.question_block(q, on_result),
            next_btn,
        ]
        app.page.update()

    def advance():
        state["i"] += 1
        show()

    if not patterns:
        return [theme.card(ft.Text("Unlock a pattern with problems to start quizzing."))]
    holder.controls = [theme.card(
        theme.heading("Quick quiz"),
        ft.Text("10 rapid questions from the patterns you've unlocked: spot the pattern, pick the "
                "data structure, call the complexity. Great for the bus."),
        ft.FilledButton("Start", icon=ft.Icons.BOLT, on_click=start),
    )]
    return [holder]


# ---- flashcards ------------------------------------------------------------

def flashcards_screen(app, pattern_id: str | None = None) -> list[ft.Control]:
    lib = app.library
    pats = [lib.pattern(pattern_id)] if pattern_id else unlocked_patterns(lib, app.progress)
    deck = [(p.name, c) for p in pats for c in p.flashcards]
    random.shuffle(deck)
    state = {"i": 0, "flipped": False, "known": 0}
    holder = ft.Column(spacing=14, horizontal_alignment=ft.CrossAxisAlignment.CENTER)
    switcher = ft.AnimatedSwitcher(ft.Container(), duration=250,
                                   transition=ft.AnimatedSwitcherTransition.SCALE)

    def face(name, text, back):
        return ft.Container(
            ft.Column([
                ft.Text(name if back else "What does this signal?", size=12, color=theme.ACCENT),
                ft.Text(text, size=19, weight=ft.FontWeight.W_600, text_align=ft.TextAlign.CENTER),
                ft.Text("tap to flip", size=11, color=theme.MUTED),
            ], horizontal_alignment=ft.CrossAxisAlignment.CENTER, alignment=ft.MainAxisAlignment.CENTER,
                spacing=14),
            key="back" if back else "front", width=min(app.width - 40, 520), height=260, padding=24,
            border_radius=18, alignment=ft.Alignment.CENTER,
            bgcolor=ft.Colors.with_opacity(0.25 if back else 0.12, theme.ACCENT), on_click=flip, ink=True,
        )

    def draw(update=True):
        if state["i"] >= len(deck):
            holder.controls = [theme.card(
                theme.heading("Deck done!"),
                ft.Text(f"You knew {state['known']} of {len(deck)} cards."),
                ft.FilledButton("Shuffle again", icon=ft.Icons.SHUFFLE,
                                on_click=lambda e: app.set_root(flashcards_screen, pattern_id)),
            )]
        else:
            name, c = deck[state["i"]]
            switcher.content = face(name, c["back"] if state["flipped"] else c["front"], state["flipped"])
            holder.controls = [
                ft.Text(f"Card {state['i'] + 1} / {len(deck)}", color=theme.MUTED),
                switcher,
                ft.Row([
                    ft.OutlinedButton("Again", icon=ft.Icons.REPLAY, on_click=lambda e: answer(False)),
                    ft.FilledButton("Got it", icon=ft.Icons.CHECK, on_click=lambda e: answer(True)),
                ], alignment=ft.MainAxisAlignment.CENTER),
            ]
        if update:
            app.page.update()

    def flip(e=None):
        state["flipped"] = not state["flipped"]
        draw()

    def answer(known):
        if known:
            state["known"] += 1
            app.progress.add_xp(1)
            app.update_stats()
        else:
            deck.append(deck[state["i"]])  # see it again later
        state["i"] += 1
        state["flipped"] = False
        draw()

    if not deck:
        return [theme.card(ft.Text("No flashcards unlocked yet."))]
    draw(update=False)
    title = f"{lib.pattern(pattern_id).name} flashcards" if pattern_id else "Pattern flashcards"
    return [theme.heading(title), holder]


# ---- profile ---------------------------------------------------------------

def profile_screen(app) -> list[ft.Control]:
    prog, lib = app.progress, app.library

    def reset(e):
        prog.xp, prog.streak, prog.completed, prog.last_active = 0, 0, {}, None
        prog.save()
        app.set_root(profile_screen)

    stats = theme.card(
        theme.heading(f"Level {prog.level}"),
        ft.ProgressBar(value=prog.level_progress, bar_height=8, border_radius=4, color=theme.ACCENT),
        ft.Text(f"{prog.xp} XP total · {prog.streak}-day streak"),
    )
    mastery = theme.card(
        theme.heading("Mastery", 18),
        *[ft.Column([
            ft.Row([ft.Text(p.name), ft.Text(f"{int(prog.pattern_mastery(p) * 100)}%", color=theme.MUTED)],
                   alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
            ft.ProgressBar(value=prog.pattern_mastery(p), bar_height=5, border_radius=3,
                           color=STATE_COLORS[node_state(p, lib, prog)]),
        ], spacing=2) for p in lib.patterns],
    )
    social = theme.card(
        theme.heading("Friends & leaderboards", 18),
        ft.Text("Coming in phase 2: sign in, add friends by username and compete on weekly XP.",
                color=theme.MUTED),
    )
    return [stats, mastery, social,
            ft.TextButton("Reset all progress", icon=ft.Icons.DELETE_OUTLINE, on_click=reset,
                          style=ft.ButtonStyle(color=theme.BAD))]
