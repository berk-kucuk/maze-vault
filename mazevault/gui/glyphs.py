"""Monochrome line glyphs for the chrome (title bar, cards, buttons).

The icon set is Lucide (see lucide.py), drawn here at one stroke weight so
every glyph matches and recolours cleanly. No icon theme is consulted, because
a user's Breeze/Papirus colours would break the black-and-white look. Only the
window controls are our own: they are thinner than any icon set's on purpose.
"""

from __future__ import annotations

from functools import lru_cache

from PyQt6.QtCore import QByteArray, QRectF, Qt
from PyQt6.QtGui import QIcon, QPainter, QPixmap
from PyQt6.QtSvg import QSvgRenderer

from mazevault.gui.lucide import ICONS

_WINDOW: dict[str, str] = {
    "win_min": '<path d="M6.5 12h11"/>',
    "win_max": '<rect x="6.5" y="6.5" width="11" height="11" rx="1"/>',
    "win_restore": '<rect x="5.5" y="8.5" width="10" height="10" rx="1"/><path d="M8.5 8.5V6.5a1 1 0 0 1 1-1h8a1 1 0 0 1 1 1v8a1 1 0 0 1-1 1h-2"/>',
    "win_close": '<path d="m6.5 6.5 11 11M17.5 6.5l-11 11"/>',
}

_PATHS: dict[str, str] = {**ICONS, **_WINDOW,
                          "star_on": ICONS["star"].replace("<path ", '<path fill="{color}" ', 1)}


_STROKE = 1.75


@lru_cache(maxsize=256)
def glyph_pixmap(name: str, size: int, color: str = "#f2f2f4", dpr: float = 2.0) -> QPixmap:
    body = _PATHS[name].replace("{color}", color)
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" '
           f'stroke="{color}" stroke-width="{_STROKE}" stroke-linecap="round" '
           f'stroke-linejoin="round">{body}</svg>')
    px = int(size * dpr)
    pm = QPixmap(px, px)
    pm.fill(Qt.GlobalColor.transparent)
    p = QPainter(pm)
    p.setRenderHint(QPainter.RenderHint.Antialiasing)
    QSvgRenderer(QByteArray(svg.encode())).render(p, QRectF(0, 0, px, px))
    p.end()
    pm.setDevicePixelRatio(dpr)
    return pm


def glyph(name: str, size: int = 18, color: str = "#f2f2f4") -> QIcon:
    return QIcon(glyph_pixmap(name, size, color))


_FILE_DIR: str | None = None


def glyph_file(name: str, color: str, stroke: float = 2.5) -> str:
    """The glyph as an .svg file, for QSS `image: url(...)` (combo arrows,
    checkmarks), which only takes paths. Written once into a private temp
    folder that is removed at exit; it holds nothing but these drawings."""
    global _FILE_DIR
    import atexit
    import os
    import shutil
    import tempfile
    if _FILE_DIR is None:
        _FILE_DIR = tempfile.mkdtemp(prefix="maze-vault-ui-")
        atexit.register(shutil.rmtree, _FILE_DIR, True)
    path = os.path.join(_FILE_DIR, f"{name}-{color.lstrip('#')}.svg")
    if not os.path.exists(path):
        body = _PATHS[name].replace("{color}", color)
        with open(path, "w", encoding="utf-8") as f:
            f.write(f'<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" '
                    f'fill="none" stroke="{color}" stroke-width="{stroke}" stroke-linecap="round" '
                    f'stroke-linejoin="round">{body}</svg>')
    return path
