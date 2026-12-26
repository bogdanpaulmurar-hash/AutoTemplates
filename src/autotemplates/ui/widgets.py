"""Small widgets shared by the windows."""

from __future__ import annotations

from PySide6.QtGui import QAction
from PySide6.QtWidgets import QHBoxLayout, QLabel, QLineEdit, QSizePolicy, QWidget

from autotemplates.ui import theme


def search_icons(edit: QLineEdit) -> None:
    """A magnifier on the left and, while there is text, a clear button on the right."""
    edit.addAction(theme.set_glyph(QAction(edit), "search", "muted"), QLineEdit.LeadingPosition)
    clear = theme.set_glyph(QAction(edit), "close", "muted")
    clear.triggered.connect(edit.clear)
    edit.addAction(clear, QLineEdit.TrailingPosition)
    clear.setVisible(False)  # after addAction, which would show it again
    edit.textChanged.connect(lambda text: clear.setVisible(bool(text)))


class KeyHints(QWidget):
    """A row of "[Key] what it does"; hints that do not fit are left out, last ones first."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._pairs: list[tuple[QLabel, QLabel]] = []
        self._hints: list[tuple[str, str]] = []
        self.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Fixed)
        self._row = QHBoxLayout(self)
        self._row.setContentsMargins(0, 0, 0, 0)
        self._row.setSpacing(6)
        self._row.addStretch(1)

    def set_hints(self, hints: list[tuple[str, str]]) -> None:
        if hints == self._hints:
            return
        self._hints = hints
        while len(self._pairs) < len(hints):
            key, text = QLabel(self), QLabel(self)
            key.setObjectName("Key")
            text.setObjectName("Hint")
            at = self._row.count() - 1
            self._row.insertWidget(at, key)
            self._row.insertWidget(at + 1, text)
            self._pairs.append((key, text))
        for i, (key, text) in enumerate(self._pairs):
            key.setText(hints[i][0] if i < len(hints) else "")
            text.setText(hints[i][1] if i < len(hints) else "")
        self._fit()

    def resizeEvent(self, event) -> None:
        super().resizeEvent(event)
        self._fit()

    def _fit(self) -> None:
        left = self.width()
        for i, (key, text) in enumerate(self._pairs):
            need = key.sizeHint().width() + text.sizeHint().width() + 2 * self._row.spacing()
            left -= need
            show = i < len(self._hints) and left >= 0
            key.setVisible(show)
            text.setVisible(show)
