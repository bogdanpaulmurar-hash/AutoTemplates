"""Settings dialog with hotkey recorder and preferences."""

from __future__ import annotations

import os
from datetime import datetime
from pathlib import Path

from PySide6.QtCore import Qt, QUrl
from PySide6.QtGui import QColor, QDesktopServices, QFont, QKeySequence, QShortcut
from PySide6.QtWidgets import (QCheckBox, QColorDialog, QComboBox, QDialog,
                               QDialogButtonBox, QFileDialog, QFontComboBox,
                               QFormLayout, QHBoxLayout, QLabel,
                               QLineEdit, QMessageBox, QPushButton, QSpinBox,
                               QTabWidget, QVBoxLayout, QWidget)

from autotemplates import __version__
from autotemplates.core import highlight
from autotemplates.core.paths import default_backup_dir
from autotemplates.core.shortcuts import HELP_KEY
from autotemplates.i18n import t
from autotemplates.platform import devpilot
from autotemplates.platform.hotkey import Hotkey
from autotemplates.ui import theme as ui_theme


def _page() -> tuple[QWidget, QFormLayout]:
    page = QWidget()
    form = QFormLayout(page)
    form.setContentsMargins(18, 18, 18, 18)
    form.setHorizontalSpacing(16)
    form.setVerticalSpacing(10)
    return page, form


class SettingsDialog(QDialog):
    """Configuration dialog for hotkeys, paths, themes, and behavior."""

    def __init__(self, controller, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.c = controller
        s = controller.settings
        self.setWindowTitle(t("settings.title"))
        self.resize(620, 560)

        lay = QVBoxLayout(self)
        tabs = QTabWidget()
        lay.addWidget(tabs)

        # ----------------------------------------------------------- General
        g, gf = _page()
        self.library = QLineEdit(str(s.library_dir) if not s.get("library_dir") else s.get("library_dir"))
        browse = QPushButton(t("settings.browse"))
        browse.clicked.connect(self._browse)
        r1 = QHBoxLayout()
        r1.addWidget(self.library, 1)
        r1.addWidget(browse)
        gf.addRow(t("settings.library"), r1)

        # Global Hotkey (Picker / Launcher)
        hk = QHBoxLayout()
        self.hotkey = QLineEdit(s.get("hotkey"))
        from PySide6.QtWidgets import QKeySequenceEdit
        self.hotkey_rec = QKeySequenceEdit()
        self.hotkey_rec.setMaximumSequenceLength(1)
        self.hotkey_rec.keySequenceChanged.connect(self._recorded)
        hk.addWidget(self.hotkey, 1)
        hk.addWidget(QLabel(t("settings.or_press")))
        hk.addWidget(self.hotkey_rec, 1)
        gf.addRow(t("settings.hotkey"), hk)
        self.hotkey_state = QLabel(controller.hotkey_status())
        self.hotkey_state.setObjectName("Hint")
        self.hotkey_state.setWordWrap(True)
        gf.addRow("", self.hotkey_state)

        # Quick Launcher toggle at main hotkey
        self.launcher_enabled = QCheckBox(t("settings.launcher_enabled"))
        self.launcher_enabled.setChecked(bool(s.get("launcher_enabled", True)))
        gf.addRow("", self.launcher_enabled)

        # Dedicated NoteIT Hotkey
        hk_n = QHBoxLayout()
        self.noteit_hotkey = QLineEdit(s.get("noteit_hotkey") or "")
        self.noteit_hotkey_rec = QKeySequenceEdit()
        self.noteit_hotkey_rec.setMaximumSequenceLength(1)
        self.noteit_hotkey_rec.keySequenceChanged.connect(self._recorded_noteit)
        hk_n.addWidget(self.noteit_hotkey, 1)
        hk_n.addWidget(QLabel(t("settings.or_press")))
        hk_n.addWidget(self.noteit_hotkey_rec, 1)
        gf.addRow(t("settings.noteit_hotkey"), hk_n)

        self.language = QComboBox()
        self.language.addItem("Română", "ro")
        self.language.addItem("English", "en")
        idx = self.language.findData(s.get("language"))
        if idx >= 0:
            self.language.setCurrentIndex(idx)
        gf.addRow(t("settings.language"), self.language)

        self.theme = QComboBox()
        self.theme.addItem(t("settings.theme_auto"), "auto")
        self.theme.addItem(t("settings.dark"), "dark")
        self.theme.addItem(t("settings.light"), "light")
        idx = self.theme.findData(s.get("theme"))
        if idx >= 0:
            self.theme.setCurrentIndex(idx)
        gf.addRow(t("settings.theme"), self.theme)

        self.autostart = QCheckBox(t("settings.autostart"))
        self.autostart.setChecked(bool(s.get("start_with_windows")))
        if devpilot.managed():
            self.autostart.setEnabled(False)
            self.autostart.setText(self.autostart.text() + " " + t("settings.devpilot_owns"))
        gf.addRow("", self.autostart)
        tabs.addTab(g, t("settings.general"))

        # --------------------------------------------------------- Insertion
        i, inf = _page()
        self.insert_mode = QComboBox()
        self.insert_mode.addItem(t("settings.mode_rich"), "rich")
        self.insert_mode.addItem(t("settings.mode_plain"), "plain")
        idx = self.insert_mode.findData(s.get("insert_mode"))
        if idx >= 0:
            self.insert_mode.setCurrentIndex(idx)
        inf.addRow(t("settings.mode"), self.insert_mode)
        inf.addRow("", QLabel(t("settings.enter_inserts")))

        self.base_font = QComboBox()
        self.base_font.addItem(t("settings.base_font_editor"), "editor")
        self.base_font.addItem(t("settings.base_font_target"), "target")
        self.base_font.setCurrentIndex(max(0, self.base_font.findData(s.get("insert_base_font"))))
        inf.addRow(t("settings.base_font"), self.base_font)

        self.images = QComboBox()
        for key in ("auto", "file", "data"):
            self.images.addItem(t(f"settings.images_{key}"), key)
        self.images.setCurrentIndex(max(0, self.images.findData(s.get("insert_images"))))
        self.images.setToolTip(t("settings.images_tip"))
        inf.addRow(t("settings.images"), self.images)

        self.office_com = QCheckBox(t("settings.office_com"))
        self.office_com.setChecked(bool(s.get("office_com_paste")))
        inf.addRow("", self.office_com)

        self.restore_clip = QCheckBox(t("settings.restore_clipboard"))
        self.restore_clip.setChecked(bool(s.get("restore_clipboard")))
        inf.addRow("", self.restore_clip)

        self.paste_delay = QSpinBox()
        self.paste_delay.setRange(0, 1000)
        self.paste_delay.setSingleStep(10)
        self.paste_delay.setValue(int(s.get("paste_delay_ms")))
        inf.addRow(t("settings.paste_delay"), self.paste_delay)

        self.restore_delay = QSpinBox()
        self.restore_delay.setRange(50, 5000)
        self.restore_delay.setSingleStep(50)
        self.restore_delay.setValue(int(s.get("restore_delay_ms")))
        inf.addRow(t("settings.restore_delay"), self.restore_delay)

        self.date_fmt = QLineEdit(s.get("date_format"))
        inf.addRow(t("settings.date_format"), self.date_fmt)
        self.time_fmt = QLineEdit(s.get("time_format"))
        inf.addRow(t("settings.time_format"), self.time_fmt)
        tabs.addTab(i, t("settings.insertion"))

        # -------------------------------------------------------------- List
        p, pf = _page()
        self.preview = QCheckBox(t("settings.preview"))
        self.preview.setChecked(bool(s.get("picker_show_preview")))
        pf.addRow("", self.preview)

        self.sort = QComboBox()
        self.sort.addItem(t("settings.sort_smart"), "smart")
        self.sort.addItem(t("settings.sort_name"), "name")
        self.sort.addItem(t("settings.sort_recent"), "recent")
        idx = self.sort.findData(s.get("picker_sort"))
        if idx >= 0:
            self.sort.setCurrentIndex(idx)
        pf.addRow(t("settings.sort"), self.sort)

        self.view = QComboBox()
        self.view.addItem(t("settings.view_groups"), "groups")
        self.view.addItem(t("settings.view_list"), "list")
        self.view.setCurrentIndex(max(0, self.view.findData(s.get("picker_view"))))
        pf.addRow(t("settings.view"), self.view)

        self.recent_count = QSpinBox()
        self.recent_count.setRange(0, 20)
        self.recent_count.setValue(int(s.get("picker_recent_count")))
        self.recent_count.setToolTip(t("settings.recent_count_tip"))
        pf.addRow(t("settings.recent_count"), self.recent_count)

        self.favs_in_folder = QCheckBox(t("settings.favourites_in_folder"))
        self.favs_in_folder.setChecked(bool(s.get("picker_favourites_in_folder")))
        pf.addRow("", self.favs_in_folder)

        self.stats_days = QSpinBox()
        self.stats_days.setRange(0, 3650)
        self.stats_days.setValue(int(s.get("stats_keep_days")))
        self.stats_days.setToolTip(t("settings.stats_keep_days_tip"))
        pf.addRow(t("settings.stats_keep_days"), self.stats_days)

        dim = QHBoxLayout()
        self.pw = QSpinBox()
        self.pw.setRange(400, 2000)
        self.pw.setValue(int(s.get("picker_width")))
        self.ph = QSpinBox()
        self.ph.setRange(300, 1400)
        self.ph.setValue(int(s.get("picker_height")))
        dim.addWidget(self.pw)
        dim.addWidget(QLabel("×"))
        dim.addWidget(self.ph)
        pf.addRow(t("settings.picker_size"), dim)

        tabs.addTab(p, t("settings.list"))

        # ------------------------------------------------------------ Editor
        e, ef = _page()
        self.ed_font = QFontComboBox()
        self.ed_font.setCurrentFont(QFont(s.get("editor_font_family")))
        self.ed_size = QSpinBox()
        self.ed_size.setRange(8, 36)
        self.ed_size.setValue(int(s.get("editor_font_size")))
        r = QHBoxLayout()
        r.addWidget(self.ed_font, 1)
        r.addWidget(self.ed_size)
        ef.addRow(t("settings.editor_font"), r)

        self.code_font = QFontComboBox()
        self.code_font.setCurrentFont(QFont(s.get("code_font_family")))
        self.code_size = QSpinBox()
        self.code_size.setRange(6, 48)
        self.code_size.setValue(int(s.get("code_font_size")))
        r2 = QHBoxLayout()
        r2.addWidget(self.code_font, 1)
        r2.addWidget(self.code_size)
        ef.addRow(t("settings.code_font"), r2)
        self.code_style = QComboBox()
        self.code_style.addItems(highlight.style_names())
        self.code_style.setCurrentText(s.get("code_style"))
        ef.addRow(t("settings.code_style"), self.code_style)
        r3 = QHBoxLayout()
        self.code_bg = QLineEdit(s.get("code_background"))
        self.code_bg.setPlaceholderText(t("settings.code_bg_auto"))
        pick = QPushButton("…")
        pick.setMaximumWidth(32)
        pick.clicked.connect(self._pick_bg)
        r3.addWidget(self.code_bg, 1)
        r3.addWidget(pick)
        ef.addRow(t("settings.code_bg"), r3)
        tabs.addTab(e, t("settings.editor"))

        # ------------------------------------------------------------ Backup
        b, bf = _page()
        what = QLabel(t("backup.what"))
        what.setWordWrap(True)
        bf.addRow(what)
        self.backup_dir = QLineEdit(str(s.backup_dir))
        browse_b = QPushButton(t("settings.browse"))
        browse_b.clicked.connect(self._browse_backup)
        rb = QHBoxLayout()
        rb.addWidget(self.backup_dir, 1)
        rb.addWidget(browse_b)
        bf.addRow(t("backup.folder"), rb)
        self.backup_auto = QComboBox()
        for key in ("off", "startup", "daily"):
            self.backup_auto.addItem(t(f"backup.auto_{key}"), key)
        self.backup_auto.setCurrentIndex(max(0, self.backup_auto.findData(s.get("backup_auto"))))
        bf.addRow(t("backup.auto"), self.backup_auto)
        self.backup_keep = QSpinBox()
        self.backup_keep.setRange(1, 200)
        self.backup_keep.setValue(int(s.get("backup_keep")))
        self.backup_keep.setToolTip(t("backup.keep_tip"))
        bf.addRow(t("backup.keep"), self.backup_keep)
        self.backup_templates = QCheckBox(t("backup.include_templates"))
        self.backup_templates.setChecked(bool(s.get("backup_include_templates")))
        self.backup_templates.setToolTip(t("backup.include_tip"))
        bf.addRow("", self.backup_templates)
        self.backup_state = QLabel()
        self.backup_state.setObjectName("Hint")
        self.backup_state.setWordWrap(True)
        bf.addRow("", self.backup_state)
        self._show_last_backup()
        rbtn = QHBoxLayout()
        for label, slot in (("backup.now", self._backup_now), ("backup.restore", self._restore),
                            ("backup.open_folder", self._open_backup_folder)):
            btn = QPushButton(t(label))
            btn.clicked.connect(slot)
            rbtn.addWidget(btn)
        rbtn.addStretch(1)
        bf.addRow(rbtn)
        controller.backup_finished.connect(self._backup_finished)
        self.finished.connect(lambda _=0: self._disconnect_backup())
        tabs.addTab(b, t("settings.backup"))

        # ------------------------------------------------------------- About
        about_page = QWidget()
        about_lay = QVBoxLayout(about_page)
        about_lay.setContentsMargins(18, 18, 18, 18)
        about_lay.setSpacing(10)
        head = QHBoxLayout()
        logo = QLabel()
        logo.setPixmap(ui_theme.app_icon().pixmap(48, 48))
        head.addWidget(logo)
        title = QLabel(f"AutoTemplates {__version__}")
        title.setObjectName("Title")
        head.addWidget(title, 1)
        about_lay.addLayout(head)
        about = QLabel(t("settings.about", data=str(controller.paths.data_dir),
                         managed=t("settings.managed_yes") if devpilot.managed() else t("settings.managed_no")))
        about.setObjectName("Muted")
        about.setWordWrap(True)
        about.setTextInteractionFlags(Qt.TextSelectableByMouse)
        about_lay.addWidget(about)
        help_btn = ui_theme.set_glyph(QPushButton(t("help.open")), "help")
        help_btn.clicked.connect(lambda: controller.show_help("settings", parent=self))
        about_lay.addWidget(help_btn, 0, Qt.AlignLeft)
        about_lay.addStretch(1)
        tabs.addTab(about_page, t("settings.about_tab"))
        QShortcut(QKeySequence(HELP_KEY), self, activated=lambda: controller.show_help("settings", parent=self))

        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.button(QDialogButtonBox.Ok).setText(t("settings.save"))
        buttons.button(QDialogButtonBox.Ok).setObjectName("Primary")
        buttons.button(QDialogButtonBox.Cancel).setText(t("editor.cancel"))
        buttons.accepted.connect(self._accept)
        buttons.rejected.connect(self.reject)
        lay.addWidget(buttons)

    def _browse(self) -> None:
        folder = QFileDialog.getExistingDirectory(self, t("settings.library"), self.library.text())
        if folder:
            self.library.setText(folder)

    # ---------------------------------------------------------------- backup
    def _backup_folder(self) -> Path:
        text = self.backup_dir.text().strip()
        return Path(os.path.expandvars(os.path.expanduser(text))) if text else default_backup_dir()

    def _browse_backup(self) -> None:
        folder = QFileDialog.getExistingDirectory(self, t("backup.folder"), self.backup_dir.text())
        if folder:
            self.backup_dir.setText(folder)

    def _show_last_backup(self) -> None:
        last = float(self.c.settings.get("backup_last") or 0)
        when = datetime.fromtimestamp(last).strftime("%d.%m.%Y %H:%M") if last else t("backup.never")
        self.backup_state.setText(t("backup.last", when=when))

    def _backup_now(self) -> None:
        if self.c.backup_now(folder=self._backup_folder(), include_templates=self.backup_templates.isChecked(),
                             keep=self.backup_keep.value()):
            self.backup_state.setText(t("backup.running"))

    def _backup_finished(self, path: str, error: str, automatic: bool) -> None:
        try:
            if path:
                self._show_last_backup()
                self.backup_state.setText(self.backup_state.text() + " · " + Path(path).name)
            else:
                self.backup_state.setText(t("backup.failed", error=error))
        except RuntimeError:  # dialog already closed
            pass

    def _disconnect_backup(self) -> None:
        try:
            self.c.backup_finished.disconnect(self._backup_finished)
        except (RuntimeError, TypeError):
            pass

    def _open_backup_folder(self) -> None:
        folder = self._backup_folder()
        try:
            folder.mkdir(parents=True, exist_ok=True)
        except OSError as exc:
            self.backup_state.setText(t("backup.failed", error=str(exc)))
            return
        QDesktopServices.openUrl(QUrl.fromLocalFile(str(folder)))

    def _restore(self) -> None:
        from autotemplates.core import backup as bk
        from autotemplates.ui.backup_dialog import RestoreDialog

        start = self._backup_folder()
        path, _ = QFileDialog.getOpenFileName(self, t("backup.choose_file"), str(start if start.is_dir() else Path.home()),
                                              t("backup.zip_filter"))
        if not path:
            return
        try:
            info = bk.read_backup(Path(path))
        except bk.BackupError as exc:
            QMessageBox.warning(self, t("restore.title"), t("backup.invalid", error=str(exc)))
            return
        dlg = RestoreDialog(self.c, info, self)
        if dlg.exec() != QDialog.Accepted:
            return
        try:
            result, safety = self.c.restore_backup(info, dlg.options())
        except (bk.BackupError, OSError) as exc:
            QMessageBox.warning(self, t("restore.title"), t("restore.failed", error=str(exc)))
            return
        parts = []
        if result.settings_changed:
            parts.append(t("restore.sum_settings", n=len(result.settings_changed)))
        if result.usage_entries:
            parts.append(t("restore.sum_usage", n=result.usage_entries))
        if result.noteit:
            parts.append(t("restore.sum_noteit"))
        if result.templates_added or result.templates_skipped:
            parts.append(t("restore.sum_templates", n=result.templates_added, r=len(result.renamed)))
        QMessageBox.information(self, t("restore.title"),
                                t("restore.done", summary=", ".join(parts) or "—", safety=safety.name))
        self.reject()  # the fields show the old values: closing keeps them from overwriting the restore

    def _recorded(self, seq: QKeySequence) -> None:
        text = seq.toString(QKeySequence.PortableText)
        if text:
            self.hotkey.setText(text.replace("Meta", "Win"))

    def _recorded_noteit(self, seq: QKeySequence) -> None:
        text = seq.toString(QKeySequence.PortableText)
        if text:
            self.noteit_hotkey.setText(text.replace("Meta", "Win"))

    def _pick_bg(self) -> None:
        col = QColorDialog.getColor(QColor(self.code_bg.text() or "#f6f8fa"), self)
        if col.isValid():
            self.code_bg.setText(col.name())

    def _accept(self) -> None:
        try:
            Hotkey.parse(self.hotkey.text().strip())
        except ValueError as exc:
            self.hotkey_state.setText(t("settings.hotkey_invalid", error=str(exc)))
            return
        noteit_hk = self.noteit_hotkey.text().strip()
        if noteit_hk:
            try:
                Hotkey.parse(noteit_hk)
            except ValueError as exc:
                self.hotkey_state.setText(f"NoteIT Hotkey invalid: {exc}")
                return
        default_lib = str(self.c.settings.library_dir) if not self.c.settings.get("library_dir") else None
        lib = self.library.text().strip()
        self.c.settings.update({
            "library_dir": "" if lib == default_lib else lib,
            "hotkey": self.hotkey.text().strip(),
            "noteit_hotkey": noteit_hk,
            "launcher_enabled": self.launcher_enabled.isChecked(),
            "language": self.language.currentData(),
            "theme": self.theme.currentData(),
            "start_with_windows": self.autostart.isChecked(),
            "insert_mode": self.insert_mode.currentData(),
            "insert_base_font": self.base_font.currentData(),
            "insert_images": self.images.currentData(),
            "office_com_paste": self.office_com.isChecked(),
            "restore_clipboard": self.restore_clip.isChecked(),
            "paste_delay_ms": self.paste_delay.value(),
            "restore_delay_ms": self.restore_delay.value(),
            "picker_show_preview": self.preview.isChecked(),
            "picker_sort": self.sort.currentData(),
            "picker_view": self.view.currentData(),
            "picker_recent_count": self.recent_count.value(),
            "picker_favourites_in_folder": self.favs_in_folder.isChecked(),
            "stats_keep_days": self.stats_days.value(),
            "picker_width": self.pw.value(),
            "picker_height": self.ph.value(),
            "editor_font_family": self.ed_font.currentFont().family(),
            "editor_font_size": self.ed_size.value(),
            "code_font_family": self.code_font.currentFont().family(),
            "code_font_size": self.code_size.value(),
            "code_style": self.code_style.currentText(),
            "code_background": self.code_bg.text().strip(),
            "date_format": self.date_fmt.text().strip(),
            "time_format": self.time_fmt.text().strip(),
            "backup_dir": "" if self._backup_folder() == default_backup_dir() else self.backup_dir.text().strip(),
            "backup_auto": self.backup_auto.currentData(),
            "backup_keep": self.backup_keep.value(),
            "backup_include_templates": self.backup_templates.isChecked(),
        })
        self.accept()
