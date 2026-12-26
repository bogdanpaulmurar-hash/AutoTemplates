# Changelog

## 0.4.0 — new look, faster list, forgiving search (not tested on Windows)
- Look: vector icons (Lucide, ISC, `ui/icons.py`) instead of font glyphs; new dark and light palettes; theme "Same as Windows"; a theme change now repaints every open window (after switching to light, icons stayed invisible and NoteIT half dark until a restart).
- Picker: kind tiles, marked search words, preview header (folder, kind, tags, use count), key hints, right-click menu, empty state; quick menu redrawn (same keys and order); shadow instead of a flat frame.
- Settings: new "List" and "About" tabs, translated buttons; NoteIT "Copy & Close" no longer shows as `Copy_Close`.
- Speed: the list is a model/delegate (typing with 1,000 templates: about 12 ms → 3–7 ms on the Linux test machine), search keys are computed once, previews are read on a background thread, library folders come from the last scan instead of a new walk.
- Search: initials ("rd" → "Reply - delay"), typo tolerance when nothing matches, what matches now counts more than how often a template was used.
- Tests: 109 pass offscreen on Linux; `--self-test` ok on Linux.

## Unreleased
- OneNote fix: on installs where pywin32 late binding raises `AttributeError: OneNote.Application.GetHierarchy` (classic OneNote present, type library not registered) the app now talks to OneNote through a PowerShell COM bridge (`platform/office.py`, `-EncodedCommand`, no script file, so no execution-policy issue). pywin32 is probed once; error messages now include the exception type, and an empty hierarchy says so. Diagnosed on Windows; the bridge itself is tested only with fakes on Linux.
- Install.bat: stops with a clear message when `scripts\install.ps1` is missing (Drive not synced yet) and also catches negative exit codes, so it no longer prints "installed" after a failure.
- OneNote: the note can go into a section (new page) or under an existing page (new subpage): the dialog is now a notebook/section/page tree with a filter; the page is moved after the parent's subtree with `UpdateHierarchy` (`core/noteit_export.place_as_subpage`, `platform/office.py`). Fix: when OneNote COM is unavailable the app no longer opens the bare `onenote:` link (OneNote answered "We couldn't open that location"); the note is copied and the real reason is shown.
- NoteIT: Ctrl+Shift+D inserts date and time (formats from the settings); Ctrl+Shift+Enter copies as plain text and closes. Both are in the guide.
- Tests: 97 pass offscreen on Linux; COM/OneNote not tested on Windows.
- Editor: larger, clearer buttons. Toolbar icons 18 -> 22 px, tool buttons min 28 px with more padding, push buttons get more padding and a minimum height (`ui/theme.py`, `ui/editor.py`). Tests not run: PySide6/pytest are unavailable in the cloud environment; verify on Windows.
