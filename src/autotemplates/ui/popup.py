"""Base of the frameless windows opened at the cursor: rounded frame, soft shadow, placement."""

from __future__ import annotations

from PySide6.QtCore import QPoint, QRectF, Qt
from PySide6.QtGui import QColor, QGuiApplication, QPainter
from PySide6.QtWidgets import QFrame, QVBoxLayout, QWidget

SHADOW = 14  # px around the frame


class PopupWindow(QWidget):
    """Put the content into ``self.frame``; sizes and positions are those of the visible frame."""

    def __init__(self) -> None:
        super().__init__(None, Qt.Tool | Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.NoDropShadowWindowHint)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.frame = QFrame(self)
        self.frame.setObjectName("PopupFrame")
        outer = QVBoxLayout(self)
        outer.setContentsMargins(SHADOW, SHADOW, SHADOW, SHADOW)
        outer.addWidget(self.frame)

    def paintEvent(self, event) -> None:
        """The shadow is painted, not a QGraphicsEffect: an effect would redraw the whole list on every change."""
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.setPen(Qt.NoPen)
        p.setBrush(QColor(0, 0, 0, 9))
        frame = QRectF(self.frame.geometry())
        for i in range(SHADOW - 3, 0, -1):
            p.drawRoundedRect(frame.adjusted(-i, -i + 3, i, i + 3), 12 + i, 12 + i)
        p.end()

    def resize_frame(self, width: int, height: int) -> None:
        self.resize(width + 2 * SHADOW, height + 2 * SHADOW)

    def place(self, pos: QPoint, above: int | None = None) -> None:
        """Moves the frame's top-left corner to ``pos``, inside the screen.

        ``above`` = bottom edge to use instead when there is no room below ``pos``.
        """
        screen = QGuiApplication.screenAt(pos) or QGuiApplication.primaryScreen()
        area = screen.availableGeometry()
        w, h = self.width() - 2 * SHADOW, self.height() - 2 * SHADOW
        y = pos.y()
        if y + h > area.bottom() and above is not None:
            y = above - h
        x = max(area.left(), min(pos.x(), area.right() - w))
        y = max(area.top(), min(y, area.bottom() - h))
        self.move(x - SHADOW, y - SHADOW)
