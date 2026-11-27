import flet as ft

from core.content import load_library
from core.progress import Progress
from ui import views
from ui.app import App


def main(page: ft.Page):
    app = App(page, load_library(), Progress.load())
    app.set_root(views.map_screen)


if __name__ == "__main__":
    ft.run(main)
