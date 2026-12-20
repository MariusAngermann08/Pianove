"""Small things of the interface that broke once: margins in list rows, quick taps that
showed nothing, buttons of the setup cut off, music off centre in dark mode."""
import os
import sys

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import pianove  # noqa: E402,F401  (sys.path for PyLay + PyLute)
import pygame  # noqa: E402


def _app(w=1024, h=768):
    from pylay import App
    return App(width=w, height=h, managed_display=True)


def test_list_item_keeps_its_margins():
    from pylay import Avatar, Switch
    from pylay.widgets.list_item import ListItem
    app = _app()
    lead, trail = Avatar(initials="A", size=32), Switch(value=True)
    row = ListItem(title="Name", leading=lead, trailing=trail)
    app.root.add_child(row)
    app.root.layout(app.screen.get_rect())
    assert lead.rect.left - row.rect.left == 16
    assert row.rect.right - trail.rect.right == 16


def test_quick_tap_shows_on_the_button():
    from pylay import Button
    app = _app()
    clicks = []
    b = Button(text="x", on_click=lambda: clicks.append(1), width=200, height=48)
    app.root.add_child(b)
    app.root.layout(app.screen.get_rect())
    app.frame(dt=1 / 60)
    for kind in (pygame.MOUSEBUTTONDOWN, pygame.MOUSEBUTTONUP):      # within one frame
        app.root.handle_event(pygame.event.Event(kind, pos=b.rect.center, button=1))
    assert clicks == [1]                                             # at once
    smallest = 1.0
    for _ in range(60):
        app.frame(dt=1 / 60)
        smallest = min(smallest, b.scale)
    assert smallest < 0.98                                           # and it can be seen
    assert abs(b.scale - 1.0) < 0.01 and b.hover_highlight < 0.05    # then it is over


def test_setup_buttons_fit():
    import pianove.context as ctx
    from pianove.ui_utils import page_shell
    old = ctx.ui
    try:
        for size in ((1024, 768), (1156, 520), (800, 480)):
            app = ctx.ui = _app(*size)
            root, card, _, next_btn = page_shell("A title", "A long explanation. " * 12,
                                                 page_id="experience", show_back=True)
            app.root.add_child(root)
            app.root.layout(app.screen.get_rect())
            assert next_btn.rect.bottom <= card.rect.bottom, size
            assert not card.scroll_active, size
    finally:
        ctx.ui = old


def test_ink_is_found_on_dark_paper_too():
    from pylute import colors
    from pianove.pages.lesson import _StaffView
    ink, paper = tuple(colors.INK), tuple(colors.PAPER)
    try:
        for new_ink, new_paper in (((0, 0, 0), (255, 255, 255)), ((226, 226, 232), (30, 30, 32))):
            colors.set_colors(ink=new_ink, paper=new_paper)
            view = _StaffView.__new__(_StaffView)
            view._ink = None
            view._offscreen = pygame.Surface((320, 200))
            view._offscreen.fill(new_paper)
            view._offscreen.fill(new_ink, pygame.Rect(40, 60, 160, 50))
            assert view._ink_extent() == (60, 109)
    finally:
        colors.set_colors(ink=ink, paper=paper)
