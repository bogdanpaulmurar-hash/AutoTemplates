"""The look: palettes (dark / light / follow Windows), style sheet, icons and the app icon, all drawn in code.

Widgets take their colours from the application style sheet through object names, and their icons from
``set_glyph``; both follow a theme change at once. No widget sets colours of its own.
"""

from __future__ import annotations

import logging
from functools import lru_cache

from PySide6.QtCore import QByteArray, QPointF, QRectF, Qt
from PySide6.QtGui import (QAction, QColor, QFont, QFontDatabase, QGuiApplication, QIcon, QLinearGradient, QPainter,
                           QPainterPath, QPalette, QPen, QPixmap)
from PySide6.QtSvg import QSvgRenderer
from PySide6.QtWidgets import QAbstractButton, QApplication

from autotemplates.core.paths import AppPaths
from autotemplates.ui import icons

log = logging.getLogger(__name__)

ACCENT = "#5b6cff"
MODES = ("auto", "dark", "light")  # auto = follow the Windows app mode

# accent = lines, focus rings; fill = buttons with white text; accent_text = coloured text (readable on bg/panel)
PALETTES = {
    "dark": dict(bg="#17181c", panel="#1e2025", panel2="#282a31", border="#33363f", text="#eceef3",
                 muted="#9ba0ad", select="#2b3154", hover="#26282f", input="#121317", accent=ACCENT,
                 fill="#5160ee", fill_hover="#6370f5", accent_text="#9aa5ff", on_accent="#ffffff", danger="#ff8080",
                 mark="#ffd166"),
    "light": dict(bg="#f4f5f8", panel="#ffffff", panel2="#eceef3", border="#d5d9e2", text="#1a1c22",
                  muted="#5c6272", select="#e2e6ff", hover="#f0f2f7", input="#ffffff", accent=ACCENT,
                  fill="#4b59e4", fill_hover="#3f4cd0", accent_text="#3d4bd1", on_accent="#ffffff", danger="#c62828",
                  mark="#a15c00"),
}

# Tile colour per kind of template (picker rows, editor tree): readable on both palettes.
KIND_COLORS = {"rich": "#7c8aff", "markdown": "#22b8a6", "text": "#8b93a7", "code": "#e29a3c", "docx": "#4a90e2",
               "rtf": "#4a90e2", "image": "#d56bb0"}
KIND_GLYPHS = {"rich": "rich", "markdown": "markdown", "text": "text", "code": "code", "docx": "doc", "rtf": "doc",
               "image": "image"}

_mode = "dark"  # palette in use, set by apply_theme


def resolve(mode: str) -> str:
    """The palette name for a setting value; ``auto`` asks the system (dark when it does not say)."""
    if mode in PALETTES:
        return mode
    app = QGuiApplication.instance()
    if mode == "auto" and app is not None:
        return "light" if app.styleHints().colorScheme() == Qt.ColorScheme.Light else "dark"
    return "dark"


def colors(mode: str = "") -> dict[str, str]:
    """Colours of a palette; without a name, of the one in use."""
    return PALETTES[resolve(mode) if mode else _mode]


def is_dark() -> bool:
    return _mode == "dark"


def _write_assets(mode: str) -> dict[str, str]:
    """Style sheets take pictures only from files: a few arrows and ticks go to the cache folder."""
    c = PALETTES[mode]
    out: dict[str, str] = {}
    folder = AppPaths.default().cache_dir / "ui"
    try:
        folder.mkdir(parents=True, exist_ok=True)
        for key, glyph, color, width in (("down", "chevron", c["muted"], 2.0), ("up", "chevronup", c["muted"], 2.0),
                                         ("right", "chevronright", c["muted"], 2.0),
                                         ("tick", "tick", c["on_accent"], 3.0)):
            path = folder / f"{mode}-{key}.svg"
            data = icons.svg(glyph, color, width=width)
            if not path.exists() or path.read_bytes() != data:
                path.write_bytes(data)
            out[key] = path.as_posix()
    except OSError:
        log.warning("Could not write the theme pictures to %s", folder, exc_info=True)
        return {}
    return out


def stylesheet(mode: str, assets: dict[str, str] | None = None) -> str:
    c = colors(mode)
    a = assets or {}
    pictures = f"""
    QComboBox::drop-down {{ border: none; width: 24px; }}
    QComboBox::down-arrow {{ image: url("{a['down']}"); width: 14px; height: 14px; }}
    QSpinBox::up-button, QSpinBox::down-button {{ background: transparent; border: none; width: 20px; }}
    QSpinBox::up-arrow {{ image: url("{a['up']}"); width: 11px; height: 11px; }}
    QSpinBox::down-arrow {{ image: url("{a['down']}"); width: 11px; height: 11px; }}
    QToolButton::menu-button {{ border: none; width: 16px; }}
    QToolButton::menu-arrow {{ image: url("{a['down']}"); width: 11px; height: 11px; }}
    QMenu::right-arrow {{ image: url("{a['right']}"); width: 14px; height: 14px; right: 6px; }}
    QTreeWidget::branch:has-children:closed {{ image: url("{a['right']}"); }}
    QTreeWidget::branch:has-children:open {{ image: url("{a['down']}"); }}
    QCheckBox::indicator {{ width: 16px; height: 16px; border: 1px solid {c['muted']}; border-radius: 5px;
        background: {c['input']}; }}
    QCheckBox::indicator:hover {{ border-color: {c['accent']}; }}
    QCheckBox::indicator:checked {{ background: {c['fill']}; border-color: {c['fill']}; image: url("{a['tick']}"); }}
    QCheckBox::indicator:disabled {{ border-color: {c['border']}; }}
    """ if a else "QCheckBox::indicator { width: 16px; height: 16px; }"
    return f"""
    QWidget {{ color: {c['text']}; }}
    QMainWindow, QDialog, QWidget#NoteITWindow {{ background: {c['bg']}; }}
    #PopupFrame {{ background: {c['bg']}; border: 1px solid {c['border']}; border-radius: 12px; }}
    QToolTip {{ background: {c['panel2']}; color: {c['text']}; border: 1px solid {c['border']}; padding: 5px 7px; }}
    QToolBar {{ background: transparent; border: none; spacing: 2px; padding: 3px 0; }}
    QToolBar::separator {{ background: {c['border']}; width: 1px; margin: 7px 6px; }}
    QToolButton {{ background: transparent; border: 1px solid transparent; border-radius: 7px; padding: 5px;
        min-width: 22px; min-height: 22px; }}
    QToolButton:hover {{ background: {c['panel2']}; }}
    QToolButton:pressed {{ background: {c['select']}; }}
    QToolButton:checked {{ background: {c['select']}; border-color: {c['accent']}; }}
    QToolButton:focus {{ border-color: {c['accent']}; }}
    QToolButton[popupMode="1"] {{ padding-right: 18px; }}
    QToolButton::menu-indicator {{ image: none; }}
    QPushButton {{ background: {c['panel2']}; border: 1px solid {c['border']}; border-radius: 8px; padding: 7px 14px;
        min-height: 20px; }}
    QPushButton:hover {{ border-color: {c['accent']}; }}
    QPushButton:pressed {{ background: {c['select']}; }}
    QPushButton:focus {{ border-color: {c['accent']}; }}
    QPushButton:disabled {{ color: {c['muted']}; background: transparent; }}
    QPushButton#Primary {{ background: {c['fill']}; color: {c['on_accent']}; border-color: {c['fill']}; font-weight: 600; }}
    QPushButton#Primary:hover {{ background: {c['fill_hover']}; border-color: {c['fill_hover']}; }}
    QPushButton#Primary:focus {{ border-color: {c['text']}; }}
    QPushButton#Primary:disabled {{ background: {c['panel2']}; border-color: {c['border']}; color: {c['muted']}; }}
    QPushButton#Danger {{ color: {c['danger']}; }}
    QLineEdit, QPlainTextEdit, QTextEdit, QTextBrowser, QSpinBox, QComboBox, QKeySequenceEdit, QFontComboBox {{
        background: {c['input']}; border: 1px solid {c['border']}; border-radius: 8px; padding: 5px 8px;
        selection-background-color: {c['fill']}; selection-color: {c['on_accent']}; }}
    QKeySequenceEdit {{ background: transparent; border: none; padding: 0; }}
    QComboBox QLineEdit, QSpinBox QLineEdit {{ background: transparent; border: none; padding: 0; }}
    QLineEdit:focus, QPlainTextEdit:focus, QTextEdit:focus, QComboBox:focus, QSpinBox:focus {{ border-color: {c['accent']}; }}
    QLineEdit:disabled, QComboBox:disabled, QSpinBox:disabled {{ color: {c['muted']}; background: transparent; }}
    QLineEdit#Search {{ font-size: 13pt; padding: 7px 4px; border-radius: 9px; }}
    QLineEdit QToolButton {{ background: transparent; border: none; padding: 0; min-width: 0; min-height: 0; }}
    QLineEdit#NoteTitle, QLineEdit#TemplateName {{ font-size: 14pt; font-weight: 600; }}
    #Paper {{ background: #ffffff; color: #1d1f24; border-color: {c['border']}; selection-background-color: #b4c0ff; selection-color: #1d1f24; }}
    QComboBox QAbstractItemView {{ background: {c['panel']}; border: 1px solid {c['border']}; padding: 4px; outline: 0;
        selection-background-color: {c['select']}; selection-color: {c['text']}; }}
    QListView, QTreeWidget {{ background: {c['panel']}; border: 1px solid {c['border']}; border-radius: 10px; outline: 0;
        padding: 4px; }}
    QListWidget::item {{ padding: 6px 8px; border-radius: 6px; }}
    QTreeWidget::item {{ padding: 4px 2px; border-radius: 6px; }}
    QListWidget::item:hover, QTreeWidget::item:hover {{ background: {c['hover']}; }}
    QListWidget::item:selected, QTreeWidget::item:selected {{ background: {c['select']}; color: {c['text']}; }}
    QTreeWidget {{ show-decoration-selected: 0; selection-background-color: {c['select']}; }}
    QTreeWidget::branch, QTreeWidget::branch:selected {{ background: transparent; }}
    QSplitter::handle {{ background: transparent; width: 8px; }}
    QStatusBar {{ background: {c['panel']}; color: {c['muted']}; border-top: 1px solid {c['border']}; }}
    QLabel#Muted, QLabel#Hint {{ color: {c['muted']}; }}
    QLabel#Hint {{ font-size: 9pt; }}
    QLabel#Title {{ font-size: 13pt; font-weight: 600; }}
    QLabel#Key {{ background: {c['panel2']}; color: {c['muted']}; border: 1px solid {c['border']}; border-radius: 5px;
        padding: 1px 6px; font-size: 8pt; font-weight: 600; }}
    QPushButton#Card {{ background: {c['panel']}; border: 1px solid {c['border']}; border-radius: 10px; text-align: left;
        padding: 0; min-width: 212px; min-height: 104px; }}
    QPushButton#Card:hover {{ background: {c['hover']}; }}
    QPushButton#Card:focus {{ background: {c['select']}; border: 1px solid {c['accent']}; }}
    QLabel#CardTitle {{ font-size: 11pt; font-weight: 600; }}
    QTabWidget::pane {{ border: 1px solid {c['border']}; border-radius: 10px; background: {c['panel']}; top: -1px; }}
    QTabBar::tab {{ background: transparent; color: {c['muted']}; padding: 8px 14px; border-bottom: 2px solid transparent; }}
    QTabBar::tab:hover {{ color: {c['text']}; }}
    QTabBar::tab:selected {{ color: {c['text']}; border-bottom-color: {c['accent']}; }}
    QGroupBox {{ border: 1px solid {c['border']}; border-radius: 10px; margin-top: 8px; padding: 10px; }}
    QMenu {{ background: {c['panel']}; border: 1px solid {c['border']}; padding: 5px; }}
    QMenu::item {{ padding: 6px 26px 6px 10px; border-radius: 5px; }}
    QMenu::item:selected {{ background: {c['select']}; }}
    QMenu::item:disabled {{ color: {c['muted']}; }}
    QMenu::icon {{ padding-left: 8px; }}
    QMenu::separator {{ height: 1px; background: {c['border']}; margin: 5px 8px; }}
    QScrollBar:vertical {{ background: transparent; width: 10px; margin: 2px; }}
    QScrollBar::handle:vertical {{ background: {c['border']}; border-radius: 3px; min-height: 30px; }}
    QScrollBar:horizontal {{ background: transparent; height: 10px; margin: 2px; }}
    QScrollBar::handle:horizontal {{ background: {c['border']}; border-radius: 3px; min-width: 30px; }}
    QScrollBar::handle:hover {{ background: {c['muted']}; }}
    QScrollBar::add-line, QScrollBar::sub-line {{ width: 0; height: 0; }}
    QScrollBar::add-page, QScrollBar::sub-page {{ background: transparent; }}
    {pictures}
    """


def _set_title_bars(app: QApplication, mode: str) -> None:
    """Tells Qt the scheme in use, so Windows draws matching title bars (Qt 6.8+)."""
    set_scheme = getattr(app.styleHints(), "setColorScheme", None)
    if set_scheme is None:
        return
    scheme = {"dark": Qt.ColorScheme.Dark, "light": Qt.ColorScheme.Light}.get(mode, Qt.ColorScheme.Unknown)
    set_scheme(scheme)  # Unknown = follow the system again


def apply_theme(app: QApplication, mode: str) -> None:
    global _mode
    _set_title_bars(app, mode)
    _mode = resolve(mode)
    if app.style().name().lower() != "fusion":
        app.setStyle("Fusion")
    app.setFont(QFont(_ui_font(), 10))
    c = colors()
    pal = QPalette()
    for role, key in ((QPalette.Window, "bg"), (QPalette.Base, "input"), (QPalette.AlternateBase, "panel2"),
                      (QPalette.Text, "text"), (QPalette.WindowText, "text"), (QPalette.Button, "panel2"),
                      (QPalette.ButtonText, "text"), (QPalette.ToolTipBase, "panel"), (QPalette.ToolTipText, "text"),
                      (QPalette.PlaceholderText, "muted"), (QPalette.Link, "accent_text"),
                      (QPalette.Highlight, "fill"), (QPalette.HighlightedText, "on_accent")):
        pal.setColor(role, QColor(c[key]))
    app.setPalette(pal)
    app.setStyleSheet(stylesheet(_mode, _write_assets(_mode)))
    refresh_icons(app)


@lru_cache(maxsize=1)
def _ui_font() -> str:
    families = set(QFontDatabase.families())
    return next((f for f in ("Segoe UI Variable Text", "Segoe UI") if f in families), QApplication.font().family())


# ----------------------------------------------------------------------------- icons
@lru_cache(maxsize=512)
def glyph_pixmap(name: str, color: str, size: int) -> QPixmap:
    """One icon at an exact size in device pixels."""
    pm = QPixmap(size, size)
    pm.fill(Qt.transparent)
    p = QPainter(pm)
    QSvgRenderer(QByteArray(icons.svg(name, color))).render(p, QRectF(0, 0, size, size))
    p.end()
    return pm


@lru_cache(maxsize=512)
def _icon(name: str, color: str, ratios: tuple[float, ...]) -> QIcon:
    icon = QIcon()
    for size in sorted({round(s * r) for s in (16, 18, 20) for r in ratios}):
        icon.addPixmap(glyph_pixmap(name, color, size))
    return icon


def glyph_icon(name: str, role: str = "text") -> QIcon:
    """An icon in a colour of the current palette (``role`` = palette key), sharp on every screen."""
    ratios = tuple(sorted({s.devicePixelRatio() for s in QGuiApplication.screens()})) or (1.0,)
    return _icon(name, colors()[role], ratios)


def kind_icon(kind: str) -> QIcon:
    """The icon of a kind of template, in that kind's colour."""
    ratios = tuple(sorted({s.devicePixelRatio() for s in QGuiApplication.screens()})) or (1.0,)
    return _icon(KIND_GLYPHS.get(kind, "text"), KIND_COLORS.get(kind, KIND_COLORS["text"]), ratios)


def set_glyph(target, name: str, role: str = "text"):
    """Gives a button or action an icon that follows theme changes (see ``refresh_icons``)."""
    target.setProperty("glyph", name)
    target.setProperty("glyphRole", role)
    target.setIcon(glyph_icon(name, role))
    return target


def set_swatch(button, color: str, glyph: str) -> None:
    """A button icon with a colour bar below it (text colour / highlight)."""
    button.setProperty("swatch", color)
    button.setProperty("glyph", glyph)
    button.setIcon(color_icon(color, glyph))


def refresh_icons(app: QApplication) -> None:
    """Redraws the icons set with ``set_glyph``/``set_swatch`` in the colours of the current palette."""
    seen: set[int] = set()
    for top in app.topLevelWidgets():
        for obj in (top, *top.findChildren(QAbstractButton), *top.findChildren(QAction)):
            name = obj.property("glyph")
            if not name or id(obj) in seen:
                continue
            seen.add(id(obj))
            swatch = obj.property("swatch")
            obj.setIcon(color_icon(swatch, name) if swatch else glyph_icon(name, obj.property("glyphRole") or "text"))


def color_icon(color: str, glyph: str = "", size: int = 40) -> QIcon:
    """An icon with a colour bar below it, or (without a glyph) a plain colour swatch."""
    pm = QPixmap(size, size)
    pm.fill(Qt.transparent)
    p = QPainter(pm)
    p.setRenderHint(QPainter.Antialiasing)
    p.setPen(Qt.NoPen)
    if glyph:
        inner = round(size * 0.72)
        p.drawPixmap(QPointF((size - inner) / 2, 0), glyph_pixmap(glyph, colors()["text"], inner))
        bar = QRectF(size * 0.1, size * 0.8, size * 0.8, size * 0.18)
    else:
        p.setPen(QColor(colors()["border"]))
        bar = QRectF(size * 0.12, size * 0.12, size * 0.76, size * 0.76)
    p.setBrush(QColor(color))
    p.drawRoundedRect(bar, size * 0.08, size * 0.08)
    p.end()
    return QIcon(pm)


def app_icon_pixmap(size: int = 256) -> QPixmap:
    pm = QPixmap(size, size)
    pm.fill(Qt.transparent)
    p = QPainter(pm)
    p.setRenderHint(QPainter.Antialiasing)
    r = QRectF(size * 0.06, size * 0.06, size * 0.88, size * 0.88)
    grad = QLinearGradient(r.topLeft(), r.bottomRight())
    grad.setColorAt(0, QColor("#6d7cff"))
    grad.setColorAt(1, QColor("#9b5cff"))
    path = QPainterPath()
    path.addRoundedRect(r, size * 0.2, size * 0.2)
    p.fillPath(path, grad)
    # a document with lines and a lightning "insert" bolt
    doc = QRectF(size * 0.27, size * 0.22, size * 0.40, size * 0.54)
    p.setPen(Qt.NoPen)
    p.setBrush(QColor(255, 255, 255, 235))
    p.drawRoundedRect(doc, size * 0.05, size * 0.05)
    pen = QPen(QColor("#6d7cff"), size * 0.035, Qt.SolidLine, Qt.RoundCap)
    p.setPen(pen)
    for i in range(4):
        y = doc.top() + size * (0.11 + i * 0.09)
        p.drawLine(QPointF(doc.left() + size * 0.07, y), QPointF(doc.right() - size * (0.07 if i % 2 == 0 else 0.15), y))
    bolt = QPainterPath()
    pts = [(0.66, 0.48), (0.56, 0.66), (0.64, 0.66), (0.58, 0.82), (0.78, 0.60), (0.69, 0.60), (0.76, 0.48)]
    bolt.moveTo(QPointF(pts[0][0] * size, pts[0][1] * size))
    for x, y in pts[1:]:
        bolt.lineTo(QPointF(x * size, y * size))
    bolt.closeSubpath()
    p.setPen(QPen(QColor("#ffffff"), size * 0.02))
    p.setBrush(QColor("#ffc83d"))
    p.drawPath(bolt)
    p.end()
    return pm


@lru_cache(maxsize=1)
def app_icon() -> QIcon:
    icon = QIcon()
    for s in (16, 20, 24, 32, 48, 64, 256):
        icon.addPixmap(app_icon_pixmap(s))
    return icon
