"""The picker's list: a light model and the painting of its rows.

``QListWidget`` builds one item object per row on every key press; here a row is a small Python object, its
second line is made only when the row is painted, and the view is reset once per search.
"""

from __future__ import annotations

from PySide6.QtCore import QAbstractListModel, QModelIndex, QRect, QRectF, QSize, Qt, Signal
from PySide6.QtGui import QColor, QFont, QFontMetrics, QPainter
from PySide6.QtWidgets import QAbstractItemView, QListView, QStyle, QStyledItemDelegate

from autotemplates.core.formats import LANGUAGE_NAMES
from autotemplates.core.library import Template, fold
from autotemplates.ui import theme

ROLE_REL = Qt.UserRole + 1
ROLE_SUB = Qt.UserRole + 2
ROLE_FAV = Qt.UserRole + 3
ROLE_IS_HEADER = Qt.UserRole + 4
ROLE_GROUP = Qt.UserRole + 5  # group key of a header or of a template inside a group
ROLE_NUM = Qt.UserRole + 6  # Alt+n number (1…9) of a template row
ROLE_COLLAPSED = Qt.UserRole + 7
ROLE_COUNT = Qt.UserRole + 8

KIND_BADGE = {"rich": "Rich", "markdown": "MD", "text": "TXT", "code": "", "docx": "DOCX", "rtf": "RTF", "image": "IMG"}

HEADER_H = 28
TILE = 30


def kind_label(tpl: Template) -> str:
    if tpl.kind == "code":
        return LANGUAGE_NAMES.get(tpl.language, tpl.language.upper() or "Code")
    return KIND_BADGE.get(tpl.kind, tpl.kind)


class Row:
    """One line of the list: a template, or the header of a group (``template`` is None)."""

    __slots__ = ("title", "template", "group", "favourite", "number", "collapsed", "count", "show_category")

    def __init__(self, title: str, *, template: Template | None = None, group: str | None = None,
                 favourite: bool = False, number: int = 0, collapsed: bool = False, count: int = 0,
                 show_category: bool = False) -> None:
        self.title = title
        self.template = template
        self.group = group
        self.favourite = favourite
        self.number = number
        self.collapsed = collapsed
        self.count = count
        self.show_category = show_category

    @property
    def is_header(self) -> bool:
        return self.template is None

    @property
    def is_stop(self) -> bool:
        """The keyboard can land here: a template or a folded header."""
        return self.template is not None or self.collapsed

    def subtitle(self) -> str:
        tpl = self.template
        if tpl is None:
            return ""
        parts = (tpl.category.replace("/", " › ") if self.show_category else "", kind_label(tpl), tpl.abbreviation,
                 " ".join(tpl.preview[:400].split())[:120])
        return " · ".join(p for p in parts if p)

    def data(self, role: int):
        if role == Qt.DisplayRole:
            return self.title
        if role == ROLE_REL:
            return self.template.rel if self.template else None
        if role == ROLE_IS_HEADER:
            return self.is_header
        if role == ROLE_GROUP:
            return self.group
        if role == ROLE_COLLAPSED:
            return self.collapsed
        if role == ROLE_NUM:
            return self.number or None
        if role == ROLE_FAV:
            return self.favourite
        if role == ROLE_COUNT:
            return self.count
        if role == ROLE_SUB:
            return self.subtitle()
        if role == Qt.AccessibleTextRole:
            return self.title if self.is_header else f"{self.title}, {self.subtitle()}"
        return None


class RowModel(QAbstractListModel):
    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.rows: list[Row] = []

    def set_rows(self, rows: list[Row]) -> None:
        self.beginResetModel()
        self.rows = rows
        self.endResetModel()

    def rowCount(self, parent=QModelIndex()) -> int:
        return 0 if parent.isValid() else len(self.rows)

    def data(self, index, role=Qt.DisplayRole):
        return self.rows[index.row()].data(role) if index.isValid() else None

    def flags(self, index):
        if not index.isValid():
            return Qt.NoItemFlags
        # A folded header is a stop for the keyboard (Enter / → opens it); an open one is only clickable.
        stop = self.rows[index.row()].is_stop
        return Qt.ItemIsEnabled | Qt.ItemIsSelectable if stop else Qt.ItemIsEnabled


class RowDelegate(QStyledItemDelegate):
    """Template: kind tile, name (search words marked, star), second line, Alt+n digit. Header: arrow, title, count."""

    def __init__(self, view: "TemplateList") -> None:
        super().__init__(view)
        self.view = view
        self.set_font(view.font())

    def set_font(self, font: QFont) -> None:
        self.name_font = QFont(font)
        self.name_font.setWeight(QFont.DemiBold)
        self.sub_font = QFont(font)
        self.sub_font.setPointSizeF(max(7.0, font.pointSizeF() - 1))
        self.name_fm = QFontMetrics(self.name_font)
        self.sub_fm = QFontMetrics(self.sub_font)
        self.row_size = QSize(200, max(TILE + 14, self.name_fm.height() + self.sub_fm.height() + 14))
        self.header_size = QSize(200, max(HEADER_H, self.sub_fm.height() + 10))

    def sizeHint(self, option, index) -> QSize:
        return self.header_size if self.view.rows[index.row()].is_header else self.row_size

    def paint(self, painter: QPainter, option, index) -> None:
        row = self.view.rows[index.row()]
        painter.save()
        painter.setRenderHint(QPainter.Antialiasing)
        c = theme.colors()
        rect = option.rect.adjusted(2, 1, -2, -1)
        selected = bool(option.state & QStyle.State_Selected)
        if selected or option.state & QStyle.State_MouseOver:
            painter.setPen(Qt.NoPen)
            painter.setBrush(QColor(c["select"] if selected else c["hover"]))
            painter.drawRoundedRect(rect, 8, 8)
        (self._paint_header if row.is_header else self._paint_template)(painter, rect, row, c)
        painter.restore()

    def _glyph(self, painter: QPainter, name: str, color: str, x: float, y: float, size: int) -> None:
        dpr = painter.device().devicePixelRatioF()
        painter.drawPixmap(QRectF(x, y, size, size), theme.glyph_pixmap(name, color, round(size * dpr)), QRectF())

    def _paint_header(self, painter: QPainter, rect: QRect, row: Row, c: dict) -> None:
        fm = self.sub_fm
        size = 14
        self._glyph(painter, "chevronright" if row.collapsed else "chevron", c["muted"],
                    rect.left() + 6, rect.center().y() - size / 2 + 1, size)
        painter.setFont(self.sub_font)
        painter.setPen(QColor(c["muted"]))
        count = str(row.count)
        count_w = fm.horizontalAdvance(count)
        painter.drawText(rect.adjusted(0, 0, -10, 0), Qt.AlignRight | Qt.AlignVCenter, count)
        left = rect.left() + 26
        width = rect.right() - 10 - count_w - 10 - left
        painter.drawText(QRect(left, rect.top(), width, rect.height()), Qt.AlignLeft | Qt.AlignVCenter,
                         fm.elidedText(row.title, Qt.ElideRight, width))

    def _paint_template(self, painter: QPainter, rect: QRect, row: Row, c: dict) -> None:
        kind = row.template.kind
        color = QColor(theme.KIND_COLORS.get(kind, theme.KIND_COLORS["text"]))
        tile = QRectF(rect.left() + 8, rect.center().y() - TILE / 2 + 0.5, TILE, TILE)
        tint = QColor(color)
        tint.setAlpha(38)
        painter.setPen(Qt.NoPen)
        painter.setBrush(tint)
        painter.drawRoundedRect(tile, 8, 8)
        self._glyph(painter, theme.KIND_GLYPHS.get(kind, "text"), color.name(), tile.left() + 7, tile.top() + 7, 16)

        left = int(tile.right()) + 10
        right = rect.right() - 10
        if row.number:
            painter.setFont(self.sub_font)
            painter.setPen(QColor(c["muted"]))
            painter.drawText(rect.adjusted(0, 0, -10, 0), Qt.AlignRight | Qt.AlignVCenter, str(row.number))
            right -= 18
        top = rect.center().y() - (self.name_fm.height() + self.sub_fm.height()) // 2
        name_w = right - left - (20 if row.favourite else 0)
        name = self.name_fm.elidedText(row.title, Qt.ElideRight, name_w)
        end = self._draw_name(painter, name, left, top + self.name_fm.ascent(), c)
        if row.favourite:
            self._glyph(painter, "starfill", c["mark"], end + 6, top + (self.name_fm.height() - 13) / 2, 13)
        painter.setFont(self.sub_font)
        painter.setPen(QColor(c["muted"]))
        painter.drawText(left, top + self.name_fm.height() + self.sub_fm.ascent(),
                         self.sub_fm.elidedText(row.subtitle(), Qt.ElideRight, right - left))

    def _draw_name(self, painter: QPainter, name: str, x: int, baseline: int, c: dict) -> int:
        """Draws the name with the searched words in the accent colour; returns where it ends."""
        painter.setFont(self.name_font)
        marked = mark_words(name, self.view.words)
        for text, hit in marked:
            painter.setPen(QColor(c["accent_text"] if hit else c["text"]))
            painter.drawText(x, baseline, text)
            x += self.name_fm.horizontalAdvance(text)
        return x


def mark_words(name: str, words: list[str]) -> list[tuple[str, bool]]:
    """Splits ``name`` into (text, is a searched word) pieces; case and diacritics are ignored."""
    folded = fold(name) if words else ""
    if not words or len(folded) != len(name):  # a letter that folds to two would shift the marks
        return [(name, False)]
    hits = [False] * len(name)
    for word in words:
        at = folded.find(word)
        while at >= 0:
            hits[at:at + len(word)] = [True] * len(word)
            at = folded.find(word, at + len(word))
    out: list[tuple[str, bool]] = []
    start = 0
    for i in range(1, len(name) + 1):
        if i == len(name) or hits[i] != hits[start]:
            out.append((name[start:i], hits[start]))
            start = i
    return out


class TemplateList(QListView):
    current_row_changed = Signal(int)
    row_clicked = Signal(int)
    row_double_clicked = Signal(int)

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.words: list[str] = []  # folded search words, marked in the names
        self.empty_text = ""
        self.empty_glyph = "searchoff"
        self._model = RowModel(self)
        self.setModel(self._model)
        self._delegate = RowDelegate(self)
        self.setItemDelegate(self._delegate)
        self.setMouseTracking(True)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.setVerticalScrollMode(QAbstractItemView.ScrollPerPixel)
        self.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.clicked.connect(lambda index: self.row_clicked.emit(index.row()))
        self.doubleClicked.connect(lambda index: self.row_double_clicked.emit(index.row()))

    @property
    def rows(self) -> list[Row]:
        return self._model.rows

    def set_rows(self, rows: list[Row], words: list[str]) -> None:
        self.words = words
        self._model.set_rows(rows)

    def count(self) -> int:
        return len(self.rows)

    def item(self, row: int) -> Row | None:
        return self.rows[row] if 0 <= row < len(self.rows) else None

    def currentRow(self) -> int:  # noqa: N802 - same names as QListWidget
        return self.currentIndex().row()

    def currentItem(self) -> Row | None:  # noqa: N802
        return self.item(self.currentRow())

    def setCurrentRow(self, row: int) -> None:  # noqa: N802
        self.setCurrentIndex(self._model.index(row, 0))

    def row_changed(self, row: int) -> None:
        index = self._model.index(row, 0)
        self._model.dataChanged.emit(index, index)

    def currentChanged(self, current, previous) -> None:  # noqa: N802
        super().currentChanged(current, previous)
        self.current_row_changed.emit(current.row())

    def changeEvent(self, event) -> None:
        if event.type() == event.Type.FontChange and hasattr(self, "_delegate"):
            self._delegate.set_font(self.font())
            self.scheduleDelayedItemsLayout()
        super().changeEvent(event)

    def paintEvent(self, event) -> None:
        super().paintEvent(event)
        if self.rows or not self.empty_text:
            return
        p = QPainter(self.viewport())
        c = theme.colors()
        area = self.viewport().rect().adjusted(24, 0, -24, 0)
        size = 32
        flags = Qt.AlignHCenter | Qt.AlignTop | Qt.TextWrapAnywhere | Qt.TextWordWrap
        text_h = p.boundingRect(area, flags, self.empty_text).height()
        top = area.center().y() - (size + 12 + text_h) // 2
        dpr = self.devicePixelRatioF()
        p.drawPixmap(QRectF(area.center().x() - size / 2, top, size, size),
                     theme.glyph_pixmap(self.empty_glyph, c["muted"], round(size * dpr)), QRectF())
        p.setPen(QColor(c["muted"]))
        p.drawText(area.adjusted(0, top + size + 12, 0, 0), flags, self.empty_text)
        p.end()
