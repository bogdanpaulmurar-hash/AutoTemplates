"""Quick menu at the cursor: choose NoteIT (quick note) or Templates."""

from __future__ import annotations

from PySide6.QtCore import QPoint, Qt, Signal
from PySide6.QtGui import QCursor
from PySide6.QtWidgets import QHBoxLayout, QLabel, QPushButton, QToolButton, QVBoxLayout

from autotemplates.i18n import t
from autotemplates.ui import theme
from autotemplates.ui.popup import PopupWindow


class QuickLauncher(PopupWindow):
    """Floating card with two choices, by mouse or keyboard (T / Enter, N, arrows, Esc)."""

    noteit_selected = Signal()
    templates_selected = Signal()

    def __init__(self, controller) -> None:
        super().__init__()
        self.controller = controller
        self.setObjectName("QuickLauncher")
        self.setFocusPolicy(Qt.StrongFocus)
        row = QHBoxLayout(self.frame)
        row.setContentsMargins(10, 10, 10, 10)
        row.setSpacing(8)
        self.btn_templates = self._card("templates", t("launcher.templates_title"), t("launcher.templates_desc"), "T")
        self.btn_noteit = self._card("note", t("launcher.noteit_title"), t("launcher.noteit_desc"), "N")
        self.btn_templates.clicked.connect(self._select_templates)
        self.btn_noteit.clicked.connect(self._select_noteit)
        row.addWidget(self.btn_noteit)
        row.addWidget(self.btn_templates)

    def _card(self, glyph: str, title: str, text: str, key: str) -> QPushButton:
        card = QPushButton()
        card.setObjectName("Card")
        card.setAccessibleName(title)
        card.setAccessibleDescription(text)
        card.setCursor(Qt.PointingHandCursor)
        card.setMinimumSize(212, 104)
        lay = QVBoxLayout(card)
        lay.setContentsMargins(12, 10, 12, 12)
        lay.setSpacing(2)
        top = QHBoxLayout()
        icon = QToolButton()  # only shows the icon; a button so that it follows the theme (set_glyph)
        icon.setAttribute(Qt.WA_TransparentForMouseEvents)
        icon.setFocusPolicy(Qt.NoFocus)
        theme.set_glyph(icon, glyph, "accent_text")
        icon.setStyleSheet("padding: 0; border: none;")
        top.addWidget(icon)
        top.addStretch(1)
        cap = QLabel(key)
        cap.setObjectName("Key")
        top.addWidget(cap)
        lay.addLayout(top)
        lay.addStretch(1)
        for name, value in (("CardTitle", title), ("Hint", text)):
            label = QLabel(value)
            label.setObjectName(name)
            label.setAttribute(Qt.WA_TransparentForMouseEvents)
            lay.addWidget(label)
        return card

    def popup(self, anchor: QPoint | None = None) -> None:
        self.adjustSize()
        pos = anchor or QCursor.pos()
        self.place(pos + QPoint(0, 4), above=pos.y() - 24)
        self.show()
        self.raise_()
        self.activateWindow()
        self.btn_templates.setFocus()

    def _select_noteit(self) -> None:
        self.hide()
        self.noteit_selected.emit()

    def _select_templates(self) -> None:
        self.hide()
        self.templates_selected.emit()

    def keyPressEvent(self, event) -> None:
        key = event.key()
        if key == Qt.Key_Escape:
            self.hide()
        elif key == Qt.Key_N:
            self._select_noteit()
        elif key == Qt.Key_T:
            self._select_templates()
        elif key == Qt.Key_F1:
            self.hide()
            self.controller.show_help("start")
        elif key in (Qt.Key_Return, Qt.Key_Enter, Qt.Key_Space):
            (self._select_noteit if self.btn_noteit.hasFocus() else self._select_templates)()
        elif key in (Qt.Key_Left, Qt.Key_Up):
            self.btn_noteit.setFocus()
        elif key in (Qt.Key_Right, Qt.Key_Down):
            self.btn_templates.setFocus()
        else:
            super().keyPressEvent(event)
