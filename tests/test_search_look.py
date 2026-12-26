"""Search ranking (initials, typos), the light list model, themes and the preview loader."""

import time

from PySide6.QtCore import Qt

from autotemplates.core.library import Library


def _library(tmp_path, *rels: str) -> Library:
    root = tmp_path / "lib"
    for rel in rels:
        path = root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("text", encoding="utf-8")
    lib = Library(root, tmp_path / "index.json", tmp_path / "usage.json")
    lib.scan()
    return lib


def _names(found) -> list[str]:
    return [t.name for t in found]


def test_initials_find_a_template(tmp_path):
    lib = _library(tmp_path, "Reply - delay.txt", "Other.txt")
    assert _names(lib.search("rd")) == ["Reply - delay"]


def test_typos_are_forgiven_only_when_nothing_matches(tmp_path):
    lib = _library(tmp_path, "Confirmare.txt", "Raport lunar.txt", "Cod.txt")
    for typed in ("confrimare", "confimare", "conformare", "rapotr lunar"):
        found, approximate = lib.search_info(typed)
        assert approximate and len(found) == 1, typed
    assert lib.search_info("confirm") == ([lib.get("Confirmare.txt")], False)
    assert lib.search_info("xyzzy") == ([], False)
    assert lib.search_info("cdo") == ([], False)  # short words must be exact


def test_name_match_beats_often_used_text_match(tmp_path):
    lib = _library(tmp_path, "Factura.txt", "Salut.txt")
    (lib.root / "Salut.txt").write_text("despre factura", encoding="utf-8")
    lib.scan()
    for _ in range(50):
        lib.usage.used("Salut.txt")
    lib.usage.set_favourite("Salut.txt", True)
    assert _names(lib.search("factura")) == ["Factura", "Salut"]


def test_get_and_folders_follow_the_changes(tmp_path):
    lib = _library(tmp_path, "A/one.txt")
    assert [f.name for f in lib.folders(cached=True)] == ["lib", "A"]
    lib.remove("A/one.txt")
    assert lib.get("A/one.txt") is None
    (lib.root / "B").mkdir()
    lib.forget_folders()
    assert "B" in [f.name for f in lib.folders(cached=True)]


def test_marked_words_in_names():
    from autotemplates.ui.templatelist import mark_words

    assert mark_words("Răspuns client", ["raspuns"]) == [("Răspuns", True), (" client", False)]
    assert mark_words("abc", []) == [("abc", False)]


def test_theme_change_redraws_icons_and_follows_the_system(qapp, home):
    from test_ui import _controller

    from autotemplates.ui import theme

    c = _controller(qapp, home)
    for mode in ("dark", "light", "auto"):
        c.settings.set("theme", mode)
        assert theme.colors() is theme.colors(mode)
    noteit = c.noteit
    c.settings.set("theme", "light")
    light = noteit.btn_new.icon().pixmap(16, 16).toImage()
    c.settings.set("theme", "dark")
    assert noteit.btn_new.icon().pixmap(16, 16).toImage() != light
    assert theme.is_dark()


def test_every_named_icon_exists(qapp):
    from autotemplates.ui import icons, theme

    for name in icons.SHAPES:
        image = theme.glyph_pixmap(name, "#ff0000", 24).toImage()
        assert any(image.pixelColor(x, y).alpha() for x in range(24) for y in range(24)), name


def test_picker_preview_loads_in_the_background(qapp, home):
    from test_ui import _controller

    c = _controller(qapp, home)
    p = c.picker
    p.popup(None)
    p.search.setText("json")
    deadline = time.time() + 5
    while '"name"' not in p.preview.toPlainText() and time.time() < deadline:
        qapp.processEvents()
        time.sleep(0.01)
    assert '"name"' in p.preview.toPlainText()
    p.search.setText("zzzz")
    assert p.current_rel() is None and p.list.empty_text and not p.preview.isVisible()
    p.search.setText("")
    assert p.list.currentItem() is not None
    assert p.list.model().data(p.list.currentIndex(), Qt.DisplayRole)
    p.hide()
