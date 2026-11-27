"""Shared colours and small widget helpers."""

from __future__ import annotations

import flet as ft

ACCENT = ft.Colors.INDIGO_400
GOOD = ft.Colors.GREEN_400
BAD = ft.Colors.RED_400
WARN = ft.Colors.AMBER_400
MUTED = ft.Colors.GREY_500
CARD_BG = ft.Colors.with_opacity(0.06, ft.Colors.ON_SURFACE)
CODE_BG = ft.Colors.with_opacity(0.35, ft.Colors.BLACK)
MONO = "JetBrains Mono"  # registered in App via page.fonts (OFL-licensed)
MONO_FALLBACK = ["Consolas", "Menlo", "Courier New", "monospace"]
MONO_FONT_URL = "https://raw.githubusercontent.com/JetBrains/JetBrainsMono/master/fonts/ttf/JetBrainsMono-Regular.ttf"
DIFFICULTY_COLORS = {"Easy": GOOD, "Medium": WARN, "Hard": BAD}


def mono(text: str, size: int = 13, color=None, weight=None) -> ft.Text:
    return ft.Text(text, font_family=MONO, font_family_fallback=MONO_FALLBACK, size=size,
                   color=color, weight=weight, no_wrap=True)


def card(*controls, padding: int = 16, spacing: int = 10, **kwargs) -> ft.Container:
    return ft.Container(
        ft.Column(list(controls), spacing=spacing),
        padding=padding, border_radius=14, bgcolor=CARD_BG, **kwargs,
    )


def heading(text: str, size: int = 20) -> ft.Text:
    return ft.Text(text, size=size, weight=ft.FontWeight.BOLD)


def pill(text: str, color) -> ft.Container:
    return ft.Container(
        ft.Text(text, size=11, weight=ft.FontWeight.BOLD, color=color),
        padding=ft.Padding.symmetric(horizontal=8, vertical=3),
        border_radius=20, border=ft.Border.all(1, color),
    )


def code_block(lines: list[str], highlight: set[int] | None = None, on_line_click=None,
               line_colors: dict[int, str] | None = None) -> ft.Container:
    """Monospace code with line numbers. Optionally clickable / highlighted lines."""
    highlight = highlight or set()
    line_colors = line_colors or {}
    rows = []
    for i, line in enumerate(lines):
        bg = line_colors.get(i) or (ft.Colors.with_opacity(0.25, ACCENT) if i in highlight else None)
        rows.append(ft.Container(
            ft.Row([mono(f"{i + 1:>2}", color=MUTED), mono(line or " ")], spacing=12),
            bgcolor=bg, padding=ft.Padding.symmetric(horizontal=8, vertical=1), border_radius=4,
            on_click=(lambda e, idx=i: on_line_click(idx)) if on_line_click else None,
            ink=bool(on_line_click),
        ))
    return ft.Container(
        ft.Row([ft.Column(rows, spacing=0, tight=True)], scroll=ft.ScrollMode.AUTO),
        bgcolor=CODE_BG, border_radius=10, padding=ft.Padding.symmetric(horizontal=4, vertical=10),
    )


def feedback(text: str = "") -> ft.Text:
    return ft.Text(text, size=14, weight=ft.FontWeight.W_600)


def set_feedback(label: ft.Text, ok: bool, text: str) -> None:
    label.value = text
    label.color = GOOD if ok else BAD
