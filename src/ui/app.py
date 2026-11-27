"""App shell: header, bottom navigation and a simple screen stack."""

from __future__ import annotations

import flet as ft

from core.content import LANGUAGE_LABELS, Library
from core.progress import Progress

from . import theme

TABS = [
    ("Map", ft.Icons.MAP_OUTLINED, ft.Icons.MAP),
    ("Quiz", ft.Icons.BOLT_OUTLINED, ft.Icons.BOLT),
    ("Cards", ft.Icons.STYLE_OUTLINED, ft.Icons.STYLE),
    ("Profile", ft.Icons.PERSON_OUTLINE, ft.Icons.PERSON),
]


class App:
    def __init__(self, page: ft.Page, library: Library, progress: Progress):
        self.page = page
        self.library = library
        self.progress = progress
        self.stack: list[tuple] = []  # (builder, args)
        self.tab = 0

        page.title = "PatternPath"
        page.theme_mode = ft.ThemeMode.DARK
        page.theme = ft.Theme(color_scheme_seed=ft.Colors.INDIGO)
        page.dark_theme = ft.Theme(color_scheme_seed=ft.Colors.INDIGO)
        page.padding = 0
        page.fonts = {theme.MONO: theme.MONO_FONT_URL}
        page.navigation_bar = ft.NavigationBar(
            destinations=[ft.NavigationBarDestination(icon=i, selected_icon=s, label=l) for l, i, s in TABS],
            on_change=self._on_tab,
        )
        page.on_resize = lambda e: self.refresh()

        self.level_text = ft.Text(size=13, weight=ft.FontWeight.BOLD)
        self.xp_bar = ft.ProgressBar(width=90, bar_height=6, border_radius=3, color=theme.ACCENT)
        self.streak_text = ft.Text(size=13, weight=ft.FontWeight.BOLD)
        self.lang = ft.Dropdown(
            value=progress.language, width=120, dense=True, text_size=13,
            options=[ft.DropdownOption(key=k, text=v) for k, v in LANGUAGE_LABELS.items()],
            on_select=self._on_language,
        )
        self.body = ft.Column(expand=True, scroll=ft.ScrollMode.AUTO, spacing=14,
                              horizontal_alignment=ft.CrossAxisAlignment.STRETCH)

    # ---- layout ------------------------------------------------------------
    @property
    def width(self) -> float:
        return self.page.width or 1000

    @property
    def is_narrow(self) -> bool:
        return self.width < 700

    def _header(self) -> ft.Control:
        self.update_stats()
        back = ft.IconButton(ft.Icons.ARROW_BACK, on_click=lambda e: self.back(),
                             visible=len(self.stack) > 1)
        return ft.Container(
            ft.Row([
                back,
                ft.Icon(ft.Icons.ROUTE, color=theme.ACCENT),
                ft.Text("PatternPath", size=18, weight=ft.FontWeight.BOLD, visible=not self.is_narrow),
                ft.Container(expand=True),
                ft.Column([self.level_text, self.xp_bar], spacing=2, tight=True),
                ft.Row([ft.Icon(ft.Icons.LOCAL_FIRE_DEPARTMENT, color=ft.Colors.ORANGE, size=18),
                        self.streak_text], spacing=2),
                self.lang,
            ], spacing=10),
            padding=ft.Padding.symmetric(horizontal=12, vertical=8),
            bgcolor=ft.Colors.with_opacity(0.04, ft.Colors.ON_SURFACE),
        )

    def update_stats(self) -> None:
        p = self.progress
        self.level_text.value = f"Lv {p.level} · {p.xp} XP"
        self.xp_bar.value = p.level_progress
        self.streak_text.value = str(p.streak)

    # ---- navigation --------------------------------------------------------
    def render(self) -> None:
        builder, args = self.stack[-1]
        self.body.controls = builder(self, *args)
        self.page.controls.clear()
        self.page.add(ft.SafeArea(
            ft.Column([
                self._header(),
                ft.Container(self.body, expand=True,
                             padding=ft.Padding.symmetric(horizontal=12 if self.is_narrow else 28, vertical=12)),
            ], expand=True, spacing=0),
            expand=True,
        ))
        self.page.update()

    def refresh(self) -> None:
        if self.stack:
            self.render()

    def go(self, builder, *args) -> None:
        self.stack.append((builder, args))
        self.render()

    def back(self) -> None:
        if len(self.stack) > 1:
            self.stack.pop()
            self.render()

    def set_root(self, builder, *args) -> None:
        self.stack = [(builder, args)]
        self.render()

    def _on_tab(self, e) -> None:
        from . import views  # local import avoids a cycle
        self.tab = e.control.selected_index
        roots = [views.map_screen, views.quiz_screen, views.flashcards_screen, views.profile_screen]
        self.set_root(roots[self.tab])

    def _on_language(self, e) -> None:
        self.progress.language = e.control.value
        self.progress.save()
        self.refresh()

    # ---- rewards -----------------------------------------------------------
    def reward(self, problem_id: str, mode: str, used_help: bool = False) -> int:
        gained = self.progress.record(problem_id, mode, used_help)
        self.toast(f"+{gained} XP" + (" (help used)" if used_help and gained > 2 else ""))
        return gained

    def toast(self, message: str) -> None:
        self.update_stats()
        self.page.show_dialog(ft.SnackBar(ft.Text(message), duration=1500))
        self.page.update()
