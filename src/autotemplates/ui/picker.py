"""The quick list opened by the hotkey: type to filter, Enter to insert.

Built once and only hidden/shown afterwards, so it opens instantly.

Keys: ↑/↓ PgUp/PgDn choose · Enter insert (formatted) · Shift+Enter insert as plain
text · Ctrl+C copy only · Alt+1…9 insert the n-th · Ctrl+E edit · Ctrl+N new ·
Ctrl+D favourite · Tab next category · Ctrl+G list/groups · Esc close.

Grouped view (``picker_view = "groups"``, see ``core/grouping.py``): ★ Favourites and
Recent on top, then one header per folder. ↑/↓ skip the headers of open groups and stop
on folded ones; ← folds the current group, → (or Enter) opens a folded one,
Ctrl+↑/↓ jump to the previous/next group. While searching every group is open.
"""

from __future__ import annotations

from PySide6.QtCore import QEvent, QPoint, Qt, QTimer, Signal
from PySide6.QtGui import QCursor, QKeySequence, QShortcut
from PySide6.QtWidgets import (QComboBox, QHBoxLayout, QLabel, QLineEdit, QMenu, QSizePolicy, QSplitter, QTextBrowser,
                               QToolButton, QVBoxLayout, QWidget)

from autotemplates.core.grouping import FAVOURITES, RECENT, Group, folder_title, group_results
from autotemplates.core.library import Template, fold
from autotemplates.core.shortcuts import PICKER_SHORTCUTS, display
from autotemplates.i18n import t
from autotemplates.ui import theme
from autotemplates.ui.popup import PopupWindow
from autotemplates.ui.templatelist import (ROLE_COLLAPSED, ROLE_COUNT, ROLE_FAV, ROLE_GROUP, ROLE_IS_HEADER, ROLE_NUM,
                                           ROLE_REL, ROLE_SUB, Row, TemplateList, kind_label)
from autotemplates.ui.widgets import KeyHints, search_icons

SLOW_PREVIEW_MS = 120  # a preview that takes longer shows the plain text from the index meanwhile


class Picker(PopupWindow):
    insert_requested = Signal(str, bool)  # rel, shift (= the other mode)
    copy_requested = Signal(str, bool)
    edit_requested = Signal(str)
    new_requested = Signal()
    noteit_requested = Signal()
    settings_requested = Signal()
    editor_requested = Signal()
    help_requested = Signal()
    favourite_toggled = Signal(str)

    def __init__(self, controller) -> None:
        super().__init__()
        self.controller = controller
        self.setObjectName("Picker")
        self._results: list[Template] = []
        self._numbered: list[int] = []  # list rows of the templates reachable with Alt+1…9
        self._category: str | None = None
        self._shown: tuple | None = None  # what the preview shows
        self._preview_timer = QTimer(self, singleShot=True, interval=40)
        self._preview_timer.timeout.connect(self._update_preview)
        self._slow_timer = QTimer(self, singleShot=True, interval=SLOW_PREVIEW_MS)
        self._slow_timer.timeout.connect(self._preview_from_index)
        controller.preview_loader.ready.connect(self._preview_ready)

        root = QVBoxLayout(self.frame)
        root.setContentsMargins(12, 12, 12, 8)
        root.setSpacing(10)
        top = QHBoxLayout()
        top.setSpacing(6)
        self.search = QLineEdit()
        self.search.setObjectName("Search")
        search_icons(self.search)
        self.search.textChanged.connect(lambda _text: self.refresh())
        self.search.installEventFilter(self)
        self.view_button = QToolButton()
        theme.set_glyph(self.view_button, "groups")
        self.view_button.setCheckable(True)
        self.view_button.toggled.connect(self._view_toggled)
        self.category = QComboBox()
        self.category.setMinimumWidth(140)
        self.category.setMaximumWidth(200)
        self.category.setFocusPolicy(Qt.ClickFocus)
        self.category.currentIndexChanged.connect(self._category_changed)
        top.addWidget(self.search, 1)
        top.addWidget(self.category)
        top.addWidget(self.view_button)
        root.addLayout(top)

        self.list = TemplateList()
        self.list.installEventFilter(self)
        self.list.current_row_changed.connect(lambda _row: self._preview_timer.start())
        self.list.row_clicked.connect(self._row_clicked)
        self.list.row_double_clicked.connect(self._row_double_clicked)
        self.list.setContextMenuPolicy(Qt.CustomContextMenu)
        self.list.customContextMenuRequested.connect(self._context_menu)
        self.preview = QTextBrowser()
        self.preview.setObjectName("Paper")  # white page: shows what will be pasted
        self.preview.setOpenLinks(False)
        self.preview_title = QLabel()
        self.preview_title.setObjectName("CardTitle")
        self.preview_info = QLabel()
        self.preview_info.setObjectName("Hint")
        for label in (self.preview_title, self.preview_info):
            label.setTextFormat(Qt.PlainText)
            label.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Fixed)  # a long name must not widen the pane
        self.preview_pane = QWidget()
        side = QVBoxLayout(self.preview_pane)
        side.setContentsMargins(4, 0, 0, 0)
        side.setSpacing(2)
        side.addWidget(self.preview_title)
        side.addWidget(self.preview_info)
        side.addSpacing(6)
        side.addWidget(self.preview, 1)
        self.split = QSplitter(Qt.Horizontal)
        self.split.addWidget(self.list)
        self.split.addWidget(self.preview_pane)
        self.split.setStretchFactor(0, 5)
        self.split.setStretchFactor(1, 6)
        self.split.setChildrenCollapsible(False)
        root.addWidget(self.split, 1)

        bottom = QHBoxLayout()
        bottom.setSpacing(2)
        self.hints = KeyHints()
        bottom.addWidget(self.hints, 1)
        for icon, tip, key, slot in (("note", "picker.noteit", "", self.noteit_requested.emit),
                                     ("new", "picker.new", "new", self.new_requested.emit),
                                     ("edit", "picker.edit", "edit", self._edit),
                                     ("editor", "picker.editor", "", self.editor_requested.emit),
                                     ("settings", "picker.settings", "settings", self.settings_requested.emit),
                                     ("help", "help.open", "", self.help_requested.emit)):
            b = QToolButton()
            theme.set_glyph(b, icon, "muted")
            b.setToolTip(t(tip) + (f" ({PICKER_SHORTCUTS[key]})" if key else ""))
            b.setFocusPolicy(Qt.NoFocus)
            b.clicked.connect(lambda _=False, run=slot: run())
            bottom.addWidget(b)
        root.addLayout(bottom)

        for name, slot in (("edit", self._edit), ("new", self.new_requested.emit), ("favourite", self._toggle_fav),
                           ("copy", lambda: self._copy(False)), ("copy_plain", lambda: self._copy(True)),
                           ("settings", self.settings_requested.emit), ("view", self.view_button.toggle),
                           ("help", self.help_requested.emit)):
            QShortcut(QKeySequence(PICKER_SHORTCUTS[name]), self, activated=slot)
        for n in range(1, 10):
            QShortcut(QKeySequence(f"Alt+{n}"), self, activated=lambda n=n: self._insert_row(n - 1))
        self.retranslate()

    # ------------------------------------------------------------------ public
    def retranslate(self) -> None:
        self.search.setPlaceholderText(t("picker.search"))
        rich = self.controller.settings.get("insert_mode") != "plain"
        formats = (t("picker.key_rich"), t("picker.key_plain"))
        self.hints.set_hints([("Enter", formats[0] if rich else formats[1]),
                              ("Shift+Enter", formats[1] if rich else formats[0]),
                              (display(PICKER_SHORTCUTS["copy"]), t("picker.key_copy")),
                              (display(PICKER_SHORTCUTS["favourite"]), t("picker.key_favourite"))])
        self.view_button.setToolTip(t("picker.group_categories") + f" ({PICKER_SHORTCUTS['view']})")
        self.reload_categories()

    def reload_categories(self) -> None:
        current = self._category
        self.category.blockSignals(True)
        self.category.clear()
        self.category.addItem(t("picker.all"), None)
        self.category.addItem("★ " + t("picker.favourites"), "★")
        for cat in self.controller.library.categories():
            self.category.addItem(folder_title(cat), cat)
        idx = max(0, self.category.findData(current)) if current else 0
        self.category.setCurrentIndex(idx)
        self._category = self.category.currentData()
        self.category.blockSignals(False)

    def popup(self, anchor: QPoint | None, hwnd: int = 0) -> None:
        s = self.controller.settings
        self.preview_pane.setVisible(bool(s.get("picker_show_preview")))
        w, h = int(s.get("picker_width")), int(s.get("picker_height"))
        if not s.get("picker_show_preview"):
            w = min(w, 460)
        self.resize_frame(w, h)
        self.search.blockSignals(True)
        self.search.clear()
        self.search.blockSignals(False)
        self.retranslate()
        self.view_button.blockSignals(True)
        self.view_button.setChecked(self._grouped())
        self.view_button.blockSignals(False)
        self.refresh()
        pos = anchor or QCursor.pos()
        self.place(pos + QPoint(0, 4), above=pos.y() - 28)
        self.show()
        self.raise_()
        self.activateWindow()
        self.search.setFocus()

    def refresh(self, *, select_rel: str | None = None, select_group: str | None = None) -> None:
        """Rebuild the list. ``select_rel`` keeps a template selected; ``select_group`` selects that
        group (its header when folded, else its first template)."""
        lib = self.controller.library
        s = self.controller.settings
        query = self.search.text()
        self._results, approximate = lib.search_info(query, category=self._category, sort=s.get("picker_sort"))
        self._numbered = []
        rows: list[Row] = []
        if approximate:
            rows.append(Row(t("picker.approximate"), count=len(self._results)))
        if self._grouped() and self._results and not approximate:
            searching = bool(query.strip())
            groups = group_results(self._results, lib.usage, searching=searching,
                                   filtered=self._category is not None,
                                   recent_count=int(s.get("picker_recent_count")),
                                   favourites_in_folder=bool(s.get("picker_favourites_in_folder")))
            collapsed = set() if searching else self._collapsed()
            for group in groups:
                folded = group.key in collapsed
                rows.append(Row(self._group_title(group), group=group.key, collapsed=folded, count=len(group.items)))
                if not folded:
                    for tpl in group.items:
                        self._add_template(rows, tpl, group.key, show_category=group.special)
        else:
            for tpl in self._results:
                self._add_template(rows, tpl, None, show_category=True)
        self.list.empty_text = "" if rows else (
            t("picker.no_match") if lib.templates else t("picker.empty_library", folder=str(lib.root)))
        self.list.empty_glyph = "searchoff" if lib.templates else "inbox"
        self.list.set_rows(rows, [] if approximate else fold(query).split())
        if self._results:
            row = self._find_row(select_rel, select_group)
            stops = self._stops()
            self.list.setCurrentRow(row if row is not None else stops[0])
        else:
            self._show_nothing()

    def _add_template(self, rows: list[Row], tpl: Template, group: str | None, *, show_category: bool) -> None:
        number = 0
        if len(self._numbered) < 9:
            self._numbered.append(len(rows))
            number = len(self._numbered)
        rows.append(Row(tpl.name, template=tpl, group=group, number=number, show_category=show_category,
                        favourite=self.controller.library.usage.favourite(tpl.rel)))

    @staticmethod
    def _group_title(group: Group) -> str:
        if group.key == FAVOURITES:
            return t("picker.favourites")
        if group.key == RECENT:
            return t("picker.recent")
        return folder_title(group.key) or t("picker.no_folder")

    def current_rel(self) -> str | None:
        item = self.list.currentItem()
        return item.data(ROLE_REL) if item else None

    # ------------------------------------------------------------------ grouped view
    def _grouped(self) -> bool:
        return self.controller.settings.get("picker_view") == "groups"

    def _collapsed(self) -> set[str]:
        return {k for k in (self.controller.settings.get("picker_collapsed") or []) if isinstance(k, str)}

    def _searching(self) -> bool:
        return bool(self.search.text().strip())

    def _is_stop(self, row: int) -> bool:
        item = self.list.item(row)
        return item is not None and item.is_stop

    def _stops(self) -> list[int]:
        """Rows the keyboard can land on: templates and folded headers."""
        return [r for r, row in enumerate(self.list.rows) if row.is_stop]

    def _find_row(self, rel: str | None, group: str | None) -> int | None:
        if rel:
            for r in range(self.list.count()):
                if self.list.item(r).data(ROLE_REL) == rel:
                    return r
        if group is not None:
            for r in range(self.list.count()):
                item = self.list.item(r)
                if item.data(ROLE_GROUP) == group and self._is_stop(r):
                    return r
        return None

    def _move(self, step: int) -> None:
        stops = self._stops()
        if not stops:
            return
        row = self.list.currentRow()
        if row in stops:
            pos = stops.index(row)
        else:  # on an open header (mouse): the next stop down / up
            later = [i for i, r in enumerate(stops) if r > row]
            pos = (later[0] - (1 if step > 0 else 0)) if later else len(stops) - 1
        self.list.setCurrentRow(stops[max(0, min(len(stops) - 1, pos + step))])

    def _group_keys(self) -> list[str]:
        keys: list[str] = []
        for r in range(self.list.count()):
            item = self.list.item(r)
            if item.data(ROLE_IS_HEADER):
                keys.append(item.data(ROLE_GROUP))
        return keys

    def _jump_group(self, step: int) -> None:
        item = self.list.currentItem()
        keys = self._group_keys()
        if not keys or item is None:
            return
        current = item.data(ROLE_GROUP)
        pos = keys.index(current) if current in keys else 0
        target = keys[max(0, min(len(keys) - 1, pos + step))]
        row = self._find_row(None, target)
        if row is not None:
            self.list.setCurrentRow(row)

    def _set_folded(self, key: str, folded: bool) -> None:
        if self._searching():
            return  # every group is open while searching
        collapsed = self._collapsed()
        if folded == (key in collapsed):
            return
        collapsed.symmetric_difference_update({key})
        self.controller.settings.set("picker_collapsed", sorted(collapsed))
        self.refresh(select_group=key)

    def _fold_current(self) -> bool:
        item = self.list.currentItem()
        if item is None or not self._grouped() or item.data(ROLE_GROUP) is None:
            return False
        self._set_folded(item.data(ROLE_GROUP), True)
        return True

    def _unfold_current(self) -> bool:
        item = self.list.currentItem()
        if item is None or not item.data(ROLE_IS_HEADER) or not item.data(ROLE_COLLAPSED):
            return False
        self._set_folded(item.data(ROLE_GROUP), False)
        return True

    def _row_clicked(self, row: int) -> None:
        item = self.list.item(row)
        if item is not None and item.is_header and item.group is not None:
            self._set_folded(item.group, not item.collapsed)
        self.search.setFocus()  # keep typing after a click

    def _row_double_clicked(self, row: int) -> None:
        item = self.list.item(row)
        if item is not None and not item.is_header:
            self._insert(False)

    def _view_toggled(self, grouped: bool) -> None:
        self.controller.settings.set("picker_view", "groups" if grouped else "list")
        self.refresh(select_rel=self.current_rel())
        self.search.setFocus()

    # ------------------------------------------------------------------ internals
    def _category_changed(self) -> None:
        self._category = self.category.currentData()
        self.refresh()

    def _current_template(self) -> Template | None:
        item = self.list.currentItem()
        return item.template if item else None

    def _show_nothing(self) -> None:
        self._preview_timer.stop()
        self._slow_timer.stop()
        self._shown = None
        self.preview_title.clear()
        self.preview_info.clear()
        self.preview.clear()
        self.preview.hide()

    def _update_preview(self) -> None:
        tpl = self._current_template()
        if tpl is None or not self.preview_pane.isVisible():
            return
        self.preview.show()
        usage = self.controller.library.usage
        used = usage.count(tpl.rel)
        self.preview_title.setText(tpl.name)
        self.preview_info.setText(" · ".join(x for x in (
            folder_title(tpl.category), kind_label(tpl), tpl.abbreviation, ", ".join(tpl.tags), tpl.description,
            t("picker.used", n=used) if used else "") if x))
        self.preview_info.setToolTip(self.preview_info.text())
        if self.controller.renderer.cached(tpl, self.controller.library.root) is not None:
            self._show_preview(tpl)
        else:  # read in the background: the file may still have to come from the cloud
            self._slow_timer.start()
            self.controller.preview_loader.request(tpl, self.controller.library.root)

    def _preview_ready(self, rel: str) -> None:
        tpl = self._current_template()
        if tpl is not None and tpl.rel == rel and self.preview_pane.isVisible():
            self._show_preview(tpl)

    def _show_preview(self, tpl: Template) -> None:
        self._slow_timer.stop()
        root = self.controller.library.root
        rendered = self.controller.renderer.render(tpl, root)
        if self._shown and self._shown[1] is rendered:
            return
        self._shown = (tpl.rel, rendered)
        if tpl.kind == "image":
            width = self.preview.viewport().width() - 16
            self.preview.setHtml(f'<img src="{tpl.path(root).as_uri()}" width="{width}"/>')
        elif rendered.html:
            self.preview.setHtml(rendered.html)
        else:
            self.preview.setPlainText(rendered.text)

    def _preview_from_index(self) -> None:
        tpl = self._current_template()
        if tpl is not None:
            self._shown = None
            self.preview.setPlainText(tpl.preview)

    def _context_menu(self, pos) -> None:
        index = self.list.indexAt(pos)
        item = self.list.item(index.row())
        if item is None or item.is_header:
            return
        self.list.setCurrentRow(index.row())
        rich = self.controller.settings.get("insert_mode") != "plain"
        menu = QMenu(self)
        for glyph, text, keys, slot in (
                ("insert", t("picker.key_rich") if rich else t("picker.key_plain"), "Enter", lambda: self._insert(False)),
                ("plain", t("picker.key_plain") if rich else t("picker.key_rich"), "Shift+Enter", lambda: self._insert(True)),
                ("copy", t("picker.key_copy"), PICKER_SHORTCUTS["copy"], lambda: self._copy(False)),
                (None, None, None, None),
                ("star", t("tree.unfav") if item.favourite else t("tree.fav"), PICKER_SHORTCUTS["favourite"], self._toggle_fav),
                ("edit", t("picker.edit"), PICKER_SHORTCUTS["edit"], self._edit)):
            if glyph is None:
                menu.addSeparator()
            else:
                menu.addAction(theme.glyph_icon(glyph), f"{text}\t{display(keys)}", slot)
        menu.exec(self.list.viewport().mapToGlobal(pos))
        menu.deleteLater()

    def _insert(self, shift: bool) -> None:
        if self._unfold_current():  # Enter on a folded header opens it
            return
        rel = self.current_rel()
        if rel:
            self.hide()
            self.insert_requested.emit(rel, shift)

    def _insert_row(self, n: int) -> None:
        """Alt+1…9: the n-th template shown (headers are not counted)."""
        if 0 <= n < len(self._numbered):
            self.list.setCurrentRow(self._numbered[n])
            self._insert(False)

    def _copy(self, shift: bool) -> None:
        if self.search.hasSelectedText():
            self.search.copy()
            return
        rel = self.current_rel()
        if rel:
            self.hide()
            self.copy_requested.emit(rel, shift)

    def _edit(self) -> None:
        rel = self.current_rel()
        self.hide()
        if rel:
            self.edit_requested.emit(rel)
        else:
            self.editor_requested.emit()

    def _toggle_fav(self) -> None:
        rel = self.current_rel()
        if rel:
            self.favourite_toggled.emit(rel)
            if self._grouped():  # the ★ group changes
                self.refresh(select_rel=rel)
                return
            self.list.currentItem().favourite = self.controller.library.usage.favourite(rel)
            self.list.row_changed(self.list.currentRow())

    def eventFilter(self, obj, event) -> bool:
        # Events can arrive while __init__ is still building the widgets.
        lst = getattr(self, "list", None)
        if lst is not None and obj in (self.search, lst) and event.type() == QEvent.KeyPress:
            key, mods = event.key(), event.modifiers()
            if key in (Qt.Key_Down, Qt.Key_Up) and mods & Qt.ControlModifier:
                self._jump_group(1 if key == Qt.Key_Down else -1)
                return True
            if key in (Qt.Key_Down, Qt.Key_Up, Qt.Key_PageDown, Qt.Key_PageUp):
                self._move({Qt.Key_Down: 1, Qt.Key_Up: -1, Qt.Key_PageDown: 8, Qt.Key_PageUp: -8}[key])
                return True
            # ←/→ fold and open groups; in the search box only while it is empty (else they move the caret).
            plain = not (mods & (Qt.ControlModifier | Qt.AltModifier | Qt.ShiftModifier))
            if key in (Qt.Key_Left, Qt.Key_Right) and plain and self._grouped() and \
                    (obj is self.list or not self.search.text()):
                if key == Qt.Key_Left:
                    self._fold_current()
                else:
                    self._unfold_current()
                return True
            if key in (Qt.Key_Return, Qt.Key_Enter):
                self._insert(bool(mods & Qt.ShiftModifier))
                return True
            if key == Qt.Key_Tab:
                self.category.setCurrentIndex((self.category.currentIndex() + 1) % self.category.count())
                return True
            if key == Qt.Key_Backtab:
                self.category.setCurrentIndex((self.category.currentIndex() - 1) % self.category.count())
                return True
        return super().eventFilter(obj, event)

    def keyPressEvent(self, event) -> None:
        if event.key() == Qt.Key_Escape:
            self.hide()
            return
        if event.key() in (Qt.Key_Return, Qt.Key_Enter) and self.list.hasFocus():
            self._insert(bool(event.modifiers() & Qt.ShiftModifier))
            return
        super().keyPressEvent(event)

    def changeEvent(self, event) -> None:
        if event.type() == QEvent.ActivationChange and not self.isActiveWindow() and self.isVisible():
            QTimer.singleShot(120, self._hide_if_inactive)
        super().changeEvent(event)

    def _hide_if_inactive(self) -> None:
        from PySide6.QtWidgets import QApplication

        if QApplication.activePopupWidget() is not None:  # the context menu or the category list
            return
        active = QApplication.activeWindow()
        if not self.isActiveWindow() and (active is None or active is self):
            self.hide()
