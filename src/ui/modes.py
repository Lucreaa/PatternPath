"""Practice-mode panels shown on the problem screen."""

from __future__ import annotations

import asyncio
import random

import flet as ft

from core.checking import is_ordered, matches
from core.content import BLANK, LANGUAGE_LABELS
from core.quiz import complexity_questions, identify_question, structure_question

from . import theme
from .theme import feedback, mono, set_feedback

MODE_ICONS = {
    "identify": ft.Icons.PSYCHOLOGY_ALT,
    "structure": ft.Icons.DATA_OBJECT,
    "approach": ft.Icons.FORMAT_LIST_NUMBERED,
    "complexity": ft.Icons.SPEED,
    "fill": ft.Icons.EDIT_NOTE,
    "bug": ft.Icons.BUG_REPORT,
    "walkthrough": ft.Icons.PLAY_CIRCLE,
    "solve": ft.Icons.CODE,
}


def build(app, problem, mode: str) -> ft.Control:
    lib = app.library
    builders = {
        "identify": lambda: mcq_panel(app, problem, "identify", [identify_question(problem, lib)]),
        "structure": lambda: mcq_panel(app, problem, "structure", [structure_question(problem, lib)]),
        "complexity": lambda: mcq_panel(app, problem, "complexity", complexity_questions(problem)),
        "approach": lambda: approach_panel(app, problem),
        "fill": lambda: fill_panel(app, problem),
        "bug": lambda: bug_panel(app, problem),
        "walkthrough": lambda: walkthrough_panel(app, problem),
        "solve": lambda: solve_panel(app, problem),
    }
    return builders[mode]()


# ---- multiple choice -------------------------------------------------------

def option_tile(text: str, on_click) -> ft.Container:
    return ft.Container(
        ft.Text(text, size=15), data=text, on_click=on_click, ink=True,
        padding=ft.Padding.symmetric(horizontal=16, vertical=12), border_radius=10,
        border=ft.Border.all(1, ft.Colors.with_opacity(0.25, ft.Colors.ON_SURFACE)),
        animate=ft.Animation(250, ft.AnimationCurve.EASE_OUT),
    )


def question_block(question, on_result) -> ft.Column:
    """A question with option tiles. on_result(correct: bool, first_try: bool) fires on a correct pick
    (and on every wrong pick with correct=False)."""
    fb = feedback()
    state = {"done": False, "wrong": False}

    def click(e):
        if state["done"]:
            return
        tile = e.control
        if tile.data == question.answer:
            state["done"] = True
            tile.bgcolor = ft.Colors.with_opacity(0.3, theme.GOOD)
            tile.border = ft.Border.all(2, theme.GOOD)
            set_feedback(fb, True, "Correct!  " + question.explanation)
            on_result(True, not state["wrong"])
        else:
            state["wrong"] = True
            tile.bgcolor = ft.Colors.with_opacity(0.25, theme.BAD)
            tile.border = ft.Border.all(2, theme.BAD)
            set_feedback(fb, False, "Not quite. Try another option.")
            on_result(False, False)
        tile.page.update()

    tiles = [option_tile(o, click) for o in question.options]
    return ft.Column([ft.Text(question.prompt, size=16, weight=ft.FontWeight.W_600), *tiles, fb], spacing=8)


def mcq_panel(app, problem, mode, questions) -> ft.Control:
    state = {"correct": 0, "help": False}

    def on_result(ok, first_try):
        if not ok:
            state["help"] = True
            return
        state["correct"] += 1
        if state["correct"] == len(questions):
            app.reward(problem.id, mode, used_help=state["help"])

    blocks = [question_block(q, on_result) for q in questions]
    extra = []
    if mode == "identify":
        tips = ft.Column([ft.Text("Look for these signals:", weight=ft.FontWeight.BOLD)]
                         + [ft.Text(f"•  {s}") for p in app.library.patterns for s in p.signals[:1]],
                         visible=False, spacing=4)

        def show_tips(e):
            tips.visible = True
            state["help"] = True
            e.control.visible = False
            app.page.update()

        extra = [ft.TextButton("Need a nudge? Show one signal per pattern", icon=ft.Icons.LIGHTBULB_OUTLINE,
                               on_click=show_tips), tips]
    return ft.Column([*blocks, *extra], spacing=18)


# ---- approach ordering -----------------------------------------------------

def approach_panel(app, problem) -> ft.Control:
    steps = problem.approach
    order = list(range(len(steps)))
    rng = random.Random()
    while order == sorted(order):
        rng.shuffle(order)
    state = {"help": False, "checked": False, "done": False}
    rows = ft.Column(spacing=6)
    fb = feedback()

    def move(pos, delta):
        new = pos + delta
        if 0 <= new < len(order) and not state["done"]:
            order[pos], order[new] = order[new], order[pos]
            state["checked"] = False
            draw()

    def draw(update=True):
        rows.controls = []
        for pos, step_idx in enumerate(order):
            color = None
            if state["checked"]:
                color = theme.GOOD if step_idx == pos else theme.BAD
            rows.controls.append(ft.Container(
                ft.Row([
                    ft.Text(f"{pos + 1}", weight=ft.FontWeight.BOLD, width=22, color=theme.ACCENT),
                    ft.Text(steps[step_idx], expand=True),
                    ft.IconButton(ft.Icons.ARROW_UPWARD, icon_size=18, on_click=lambda e, p=pos: move(p, -1),
                                  disabled=pos == 0),
                    ft.IconButton(ft.Icons.ARROW_DOWNWARD, icon_size=18, on_click=lambda e, p=pos: move(p, 1),
                                  disabled=pos == len(order) - 1),
                ], spacing=4),
                padding=ft.Padding.only(left=12, right=4, top=2, bottom=2), border_radius=10,
                bgcolor=theme.CARD_BG,
                border=ft.Border.all(2, color) if color else None,
            ))
        if update:
            app.page.update()

    def check(e):
        state["checked"] = True
        if is_ordered(order):
            state["done"] = True
            set_feedback(fb, True, "Perfect order!")
            draw()
            app.reward(problem.id, "approach", used_help=state["help"])
        else:
            wrong = sum(1 for pos, idx in enumerate(order) if idx != pos)
            state["help"] = True
            set_feedback(fb, False, f"{wrong} step(s) out of place (red). Keep going!")
            draw()

    def hint(e):
        state["help"] = True
        first_wrong = next((p for p, idx in enumerate(order) if idx != p), None)
        if first_wrong is not None:
            j = order.index(first_wrong)
            order[first_wrong], order[j] = order[j], order[first_wrong]
            set_feedback(fb, True, f"Placed step {first_wrong + 1} for you.")
        draw()

    rows_container = ft.Column([
        ft.Text("Put the solution steps in the right order.", size=16, weight=ft.FontWeight.W_600),
        rows,
        ft.Row([ft.FilledButton("Check order", icon=ft.Icons.CHECK, on_click=check),
                ft.TextButton("Place one step for me", icon=ft.Icons.LIGHTBULB_OUTLINE, on_click=hint)], wrap=True),
        fb,
    ], spacing=10)
    draw(update=False)
    return rows_container


# ---- fill in the blanks ----------------------------------------------------

def fill_panel(app, problem) -> ft.Control:
    lang = app.progress.language
    code, blanks = problem.blanked_solution(lang)
    for n in range(1, len(blanks) + 1):
        code = code.replace(BLANK, f"__{n}__", 1)
    state = {"help": False}
    fb = feedback()
    fields = [
        ft.TextField(label=f"Blank {n}", dense=True, text_style=ft.TextStyle(font_family=theme.MONO),
                     border_color=None, expand=True)
        for n in range(1, len(blanks) + 1)
    ]

    def check(e):
        results = [matches(f.value or "", b.answers, lang) for f, b in zip(fields, blanks)]
        for f, ok in zip(fields, results):
            f.border_color = theme.GOOD if ok else theme.BAD
        if all(results):
            set_feedback(fb, True, "All blanks correct!")
            app.reward(problem.id, "fill", used_help=state["help"])
        else:
            state["help"] = True
            set_feedback(fb, False, f"{results.count(False)} blank(s) wrong. Exact syntax counts (spacing doesn't).")
        app.page.update()

    def reveal(e):
        state["help"] = True
        for f, b in zip(fields, blanks):
            f.value = b.answer
        set_feedback(fb, False, "Answers revealed. Press Check to bank half XP.")
        app.page.update()

    return ft.Column([
        ft.Text(f"Fill in the blanks ({LANGUAGE_LABELS[lang]})", size=16, weight=ft.FontWeight.W_600),
        theme.code_block(code.split("\n")),
        ft.ResponsiveRow([ft.Container(f, col={"xs": 12, "md": 6}) for f in fields]),
        ft.Row([ft.FilledButton("Check", icon=ft.Icons.CHECK, on_click=check),
                ft.TextButton("Reveal answers", icon=ft.Icons.VISIBILITY, on_click=reveal)], wrap=True),
        fb,
    ], spacing=10)


# ---- spot the bug ----------------------------------------------------------

def bug_panel(app, problem) -> ft.Control:
    lang = app.progress.language
    lines, bad_idx, correct = problem.buggy_solution(lang)
    explain = problem.bug[lang].explain
    state = {"help": False, "found": False, "colors": {}}
    fb = feedback()
    code_holder = ft.Container()
    fix_field = ft.TextField(label="Type the corrected line", dense=True,
                             text_style=ft.TextStyle(font_family=theme.MONO), visible=False)
    fix_row = ft.Row(visible=False, wrap=True)

    def draw_code():
        code_holder.content = theme.code_block(lines, on_line_click=None if state["found"] else pick,
                                               line_colors=state["colors"])

    def pick(idx):
        if idx == bad_idx:
            state["found"] = True
            state["colors"] = {idx: ft.Colors.with_opacity(0.3, theme.WARN)}
            fix_field.value = lines[idx].strip()
            fix_field.visible = fix_row.visible = True
            set_feedback(fb, True, "Found it! Now fix that line.")
        else:
            state["help"] = True
            state["colors"][idx] = ft.Colors.with_opacity(0.25, theme.BAD)
            set_feedback(fb, False, f"Line {idx + 1} is fine. Look again.")
        draw_code()
        app.page.update()

    def check_fix(e):
        if matches(fix_field.value or "", [correct], lang):
            fix_field.border_color = theme.GOOD
            state["colors"] = {bad_idx: ft.Colors.with_opacity(0.3, theme.GOOD)}
            lines[bad_idx] = lines[bad_idx][: len(lines[bad_idx]) - len(lines[bad_idx].lstrip())] + correct
            draw_code()
            set_feedback(fb, True, "Fixed!  " + explain)
            app.reward(problem.id, "bug", used_help=state["help"])
        else:
            state["help"] = True
            fix_field.border_color = theme.BAD
            set_feedback(fb, False, "That line still isn't right.")
        app.page.update()

    def reveal(e):
        state["help"] = True
        if not state["found"]:
            pick(bad_idx)
        fix_field.value = correct
        set_feedback(fb, False, explain + "  Press Check fix to bank half XP.")
        app.page.update()

    fix_row.controls = [ft.FilledButton("Check fix", icon=ft.Icons.BUILD, on_click=check_fix)]
    draw_code()
    return ft.Column([
        ft.Text(f"One line has a bug ({LANGUAGE_LABELS[lang]}). Tap it.", size=16, weight=ft.FontWeight.W_600),
        code_holder, fix_field, fix_row,
        ft.TextButton("Show me the bug", icon=ft.Icons.VISIBILITY, on_click=reveal),
        fb,
    ], spacing=10)


# ---- animated walkthrough --------------------------------------------------

def walkthrough_panel(app, problem) -> ft.Control:
    trace = problem.trace
    lang = app.progress.language
    if not trace:
        return ft.Text("No walkthrough for this problem yet.")
    values, frames = trace["array"], trace["frames"]
    state = {"i": 0, "playing": False, "rewarded": False}
    cell = 40 if app.is_narrow else 52

    cells = [ft.Container(
        ft.Text(str(v), size=15 if len(str(v)) < 4 else 11, weight=ft.FontWeight.BOLD),
        width=cell, height=cell, alignment=ft.Alignment.CENTER, border_radius=8, bgcolor=theme.CARD_BG,
        animate=ft.Animation(300, ft.AnimationCurve.EASE_OUT),
        animate_scale=ft.Animation(300, ft.AnimationCurve.EASE_OUT),
    ) for v in values]
    pointer_labels = [ft.Text("", size=12, color=theme.WARN, weight=ft.FontWeight.BOLD,
                              width=cell, text_align=ft.TextAlign.CENTER) for _ in values]
    index_labels = [ft.Text(str(i), size=10, color=theme.MUTED, width=cell, text_align=ft.TextAlign.CENTER)
                    for i in range(len(values))]
    vars_row = ft.Row(wrap=True, spacing=6)
    note = ft.Text(size=15, weight=ft.FontWeight.W_500)
    counter = ft.Text(color=theme.MUTED)
    step_texts = [ft.Container(ft.Text(f"{n + 1}. {s}", size=13), padding=6, border_radius=6,
                               animate=ft.Animation(250)) for n, s in enumerate(problem.approach)]
    play_btn = ft.FilledButton("Play", icon=ft.Icons.PLAY_ARROW)

    def show(i, update=True):
        state["i"] = i
        f = frames[i]
        hl = set(f.get("highlight", []))
        pointers: dict[int, list[str]] = {}
        for name, idx in (f.get("pointers") or {}).items():
            pointers.setdefault(idx, []).append(name)
        for k, c in enumerate(cells):
            active = k in hl
            c.bgcolor = ft.Colors.with_opacity(0.55, theme.ACCENT) if active else theme.CARD_BG
            c.scale = 1.12 if active else 1.0
            c.border = ft.Border.all(2, theme.WARN) if k in pointers else None
            pointer_labels[k].value = ",".join(pointers.get(k, [])) and "▲ " + ",".join(pointers[k])
        vars_row.controls = [theme.pill(f"{k} = {v}", theme.ACCENT) for k, v in (f.get("vars") or {}).items()]
        note.value = f.get("note", "")
        counter.value = f"Step {i + 1} / {len(frames)}"
        for n, st in enumerate(step_texts):
            st.bgcolor = ft.Colors.with_opacity(0.3, theme.ACCENT) if n == f["step"] else None
        if i == len(frames) - 1 and not state["rewarded"]:
            state["rewarded"] = True
            if not app.progress.is_done(problem.id, "walkthrough"):
                app.progress.record(problem.id, "walkthrough")
                app.update_stats()
        if update:
            app.page.update()

    def step(delta):
        show(max(0, min(len(frames) - 1, state["i"] + delta)))

    async def autoplay():
        state["playing"] = True
        play_btn.content, play_btn.icon = "Pause", ft.Icons.PAUSE
        if state["i"] == len(frames) - 1:
            show(0)
        while state["playing"] and state["i"] < len(frames) - 1:
            await asyncio.sleep(1.4)
            if not state["playing"] or play_btn.page is None:
                break
            step(1)
        state["playing"] = False
        play_btn.content, play_btn.icon = "Play", ft.Icons.PLAY_ARROW
        if play_btn.page is not None:
            app.page.update()

    def toggle(e):
        if state["playing"]:
            state["playing"] = False
        else:
            app.page.run_task(autoplay)

    play_btn.on_click = toggle

    # Code "typing" animation.
    code_lines = problem.solution(lang).split("\n")
    typed = [mono("") for _ in code_lines]
    type_btn = ft.OutlinedButton("Type out the code", icon=ft.Icons.KEYBOARD)

    async def type_code():
        type_btn.disabled = True
        for t in typed:
            t.value = ""
        for t, line in zip(typed, code_lines):
            chunk = max(2, len(line) // 6)
            for end in range(0, len(line) + chunk, chunk):
                t.value = line[:end]
                app.page.update()
                await asyncio.sleep(0.025)
            if type_btn.page is None:
                return
        type_btn.disabled = False
        app.page.update()

    type_btn.on_click = lambda e: app.page.run_task(type_code)

    show(0, update=False)
    array_view = ft.Row([
        ft.Column([index_labels[k], cells[k], pointer_labels[k]], spacing=4,
                  horizontal_alignment=ft.CrossAxisAlignment.CENTER)
        for k in range(len(values))
    ], spacing=6, scroll=ft.ScrollMode.AUTO)
    return ft.Column([
        ft.Text("Watch the algorithm run", size=16, weight=ft.FontWeight.W_600),
        theme.card(array_view, vars_row, note, padding=14),
        ft.Row([ft.IconButton(ft.Icons.SKIP_PREVIOUS, on_click=lambda e: step(-1)), play_btn,
                ft.IconButton(ft.Icons.SKIP_NEXT, on_click=lambda e: step(1)), counter]),
        ft.Column(step_texts, spacing=2),
        ft.Divider(),
        ft.Row([ft.Text(f"Code ({LANGUAGE_LABELS[lang]})", weight=ft.FontWeight.W_600), type_btn], wrap=True),
        ft.Container(ft.Row([ft.Column(typed, spacing=1, tight=True)], scroll=ft.ScrollMode.AUTO),
                     bgcolor=theme.CODE_BG, border_radius=10, padding=12),
    ], spacing=10)


# ---- full solve (on LeetCode) ----------------------------------------------

def solve_panel(app, problem) -> ft.Control:
    lang = app.progress.language
    state = {"hints": 0, "solution": False}
    hint_col = ft.Column(spacing=6)
    hint_btn = ft.OutlinedButton("Reveal hint 1", icon=ft.Icons.LIGHTBULB_OUTLINE)
    solution_box = ft.Container(theme.code_block(problem.solution(lang).split("\n")), visible=False)

    def next_hint(e):
        n = state["hints"]
        if n < len(problem.hints):
            hint_col.controls.append(theme.card(ft.Text(f"Hint {n + 1}: {problem.hints[n]}"), padding=10))
            state["hints"] += 1
        if state["hints"] >= len(problem.hints):
            hint_btn.visible = False
        else:
            hint_btn.content = f"Reveal hint {state['hints'] + 1}"
        app.page.update()

    def show_solution(e):
        state["solution"] = True
        solution_box.visible = True
        e.control.visible = False
        app.page.update()

    def solved(e):
        app.reward(problem.id, "solve", used_help=state["solution"])

    hint_btn.on_click = next_hint
    num = problem.similar.get("number")
    return ft.Column([
        ft.Text("Write the full solution on LeetCode", size=16, weight=ft.FontWeight.W_600),
        ft.Text(f"This problem practises the same idea as LeetCode #{num}. Solve it there in "
                f"{LANGUAGE_LABELS[lang]}, then come back and mark it done.", color=theme.MUTED),
        ft.Row([
            ft.FilledButton("Open on LeetCode", icon=ft.Icons.OPEN_IN_NEW, url=problem.leetcode_url),
            ft.Button("I solved it", icon=ft.Icons.TASK_ALT, on_click=solved),
        ], wrap=True),
        ft.Divider(),
        ft.Text("Stuck? Hints unlock one at a time.", weight=ft.FontWeight.W_600),
        hint_col, hint_btn,
        ft.TextButton("Show reference solution (halves XP)", icon=ft.Icons.VISIBILITY, on_click=show_solution),
        solution_box,
    ], spacing=10)
