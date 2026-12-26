"""The template library: a folder of files, indexed for instant search.

* Every supported file under the library folder is a template; its sub-folder
  is the category (``Emails/Reply - delay.html`` → category ``Emails``).
* ``<name>.assets`` folders hold the pictures of editor templates and are
  not templates themselves. Hidden files and Office lock files (``~$…``) are skipped.
* The index (name, category, tags, preview, search text) is cached in the data
  folder by path + size + mtime, so only new or changed files are read again.
* Usage statistics and favourites are local (data folder), so the library can
  be synced (Google Drive, OneDrive) without conflicts.
"""

from __future__ import annotations

import json
import logging
import os
import re
import threading
import time
import unicodedata
from dataclasses import asdict, dataclass, field
from functools import cached_property
from pathlib import Path

from autotemplates.core import formats

log = logging.getLogger(__name__)

INDEX_VERSION = 2
PREVIEW_CHARS = 600
SEARCH_CHARS = 6000
ASSETS_SUFFIX = ".assets"
_WORD_RE = re.compile(r"[^\W_]+")


def fold(text: str) -> str:
    """Lower-case without diacritics: ``ă`` finds ``a`` (Romanian keyboards optional)."""
    if text.isascii():
        return text.lower()
    norm = unicodedata.normalize("NFKD", text.lower())
    return "".join(c for c in norm if not unicodedata.combining(c))


@dataclass(frozen=True)
class SearchKeys:
    """Folded texts used for ranking, computed once per template."""

    name: str
    category: str
    abbreviation: str
    tags: tuple[str, ...]
    initials: str  # "Reply - delay" -> "rd"
    words: tuple[str, ...]  # words of the name, tags, abbreviation and category (typo search)


@dataclass
class Template:
    rel: str  # path relative to the library, with "/" separators
    name: str
    category: str
    kind: str
    language: str = ""
    tags: list[str] = field(default_factory=list)
    abbreviation: str = ""
    description: str = ""
    mode: str = ""  # "" (use the setting) | rich | plain
    preview: str = ""
    search: str = ""
    size: int = 0
    mtime: float = 0.0

    def path(self, root: Path) -> Path:
        return root / Path(self.rel)

    @cached_property
    def keys(self) -> SearchKeys:
        name, category = fold(self.name), fold(self.category)
        tags, abbr = tuple(fold(t) for t in self.tags), fold(self.abbreviation)
        name_words = _WORD_RE.findall(name)
        words = dict.fromkeys(name_words + _WORD_RE.findall(" ".join((*tags, abbr, category))))
        return SearchKeys(name, category, abbr, tags, "".join(w[0] for w in name_words), tuple(words))

    @property
    def editable_rich(self) -> bool:
        return self.kind == "rich"

    @property
    def editable_text(self) -> bool:
        return self.kind in ("text", "code", "markdown")


def _read_template(root: Path, path: Path, stat: os.stat_result) -> Template | None:
    kind = formats.kind_for(path)
    if kind is None:
        return None
    rel = path.relative_to(root).as_posix()
    category = path.parent.relative_to(root).as_posix()
    category = "" if category == "." else category
    meta: dict[str, str] = {}
    text = formats.plain_text(path, kind)
    if kind == "rich":
        try:
            meta = formats.read_meta(formats.read_text(path))
        except OSError:
            meta = {}
    tags = [t.strip() for t in meta.get("tags", "").split(",") if t.strip()]
    abbreviation, description = meta.get("abbreviation", "").strip(), meta.get("description", "").strip()
    return Template(
        rel=rel,
        name=path.stem,
        category=category,
        kind=kind,
        language=formats.language_for(path) if kind == "code" else ("markdown" if kind == "markdown" else ""),
        tags=tags,
        abbreviation=abbreviation,
        description=description,
        mode=meta.get("mode", "").strip() if meta.get("mode", "").strip() in ("rich", "plain") else "",
        preview=re.sub(r"\s+\n", "\n", text[:PREVIEW_CHARS]),
        size=stat.st_size,
        mtime=stat.st_mtime,
        search=fold(" ".join([path.stem, category.replace("/", " "), " ".join(tags), abbreviation, description,
                              path.suffix, text[:SEARCH_CHARS]])),
    )


class Usage:
    """Use count, last use and favourites per template (local JSON)."""

    def __init__(self, path: Path) -> None:
        self.path = path
        self.data: dict[str, dict] = {}
        self._lock = threading.Lock()
        try:
            loaded = json.loads(path.read_text(encoding="utf-8"))
            if isinstance(loaded, dict):
                self.data = {k: v for k, v in loaded.items() if isinstance(v, dict)}
        except (OSError, ValueError):
            pass

    def save(self) -> None:
        with self._lock:
            try:
                self.path.parent.mkdir(parents=True, exist_ok=True)
                tmp = self.path.with_suffix(".tmp")
                tmp.write_text(json.dumps(self.data, ensure_ascii=False), encoding="utf-8")
                os.replace(tmp, self.path)
            except OSError:
                log.exception("Could not save usage statistics")

    def used(self, rel: str) -> None:
        entry = self.data.setdefault(rel, {})
        entry["count"] = int(entry.get("count", 0)) + 1
        entry["last"] = time.time()
        self.save()

    def count(self, rel: str) -> int:
        return int(self.data.get(rel, {}).get("count", 0))

    def last(self, rel: str) -> float:
        return float(self.data.get(rel, {}).get("last", 0))

    def favourite(self, rel: str) -> bool:
        return bool(self.data.get(rel, {}).get("fav"))

    def set_favourite(self, rel: str, value: bool) -> None:
        self.data.setdefault(rel, {})["fav"] = bool(value)
        self.save()

    def rename(self, old: str, new: str) -> None:
        self.rename_many({old: new})

    def rename_many(self, mapping: dict[str, str]) -> None:
        """Moved templates keep their statistics (old rel -> new rel)."""
        changed = False
        for old, new in mapping.items():
            if old != new and old in self.data:
                entry = self.data.pop(old)
                entry.pop("deleted", None)
                self.data[new] = entry
                changed = True
        if changed:
            self.save()

    def mark_deleted(self, rels, now: float | None = None) -> None:
        """Deleted templates keep their statistics for a while (restore from the Recycle Bin)."""
        now = time.time() if now is None else now
        changed = False
        for rel in rels:
            if rel in self.data:
                self.data[rel]["deleted"] = now
                changed = True
        if changed:
            self.save()

    def purge(self, present, keep_days: int, now: float | None = None) -> int:
        """Restored templates get their statistics back; others expire after ``keep_days``.

        ``present`` = rels currently in the library. Returns the number of forgotten entries.
        """
        now = time.time() if now is None else now
        present = set(present)
        removed = 0
        changed = False
        for rel in list(self.data):
            entry = self.data[rel]
            if "deleted" not in entry:
                continue
            if rel in present:
                entry.pop("deleted")
                changed = True
            elif now - float(entry["deleted"]) >= max(0, int(keep_days)) * 86400:
                del self.data[rel]
                removed += 1
                changed = True
        if changed:
            self.save()
        return removed


class Library:
    def __init__(self, root: Path, index_file: Path, usage_file: Path) -> None:
        self.root = Path(root)
        self.index_file = index_file
        self.usage = Usage(usage_file)
        self._lock = threading.RLock()
        self.templates = []
        self._folders: list[Path] | None = None  # known since the last scan
        self._load_index()

    @property
    def templates(self) -> list[Template]:
        """The templates, sorted by category and name. Assign a new list to change it (``get`` keeps an index)."""
        return self._templates

    @templates.setter
    def templates(self, value: list[Template]) -> None:
        with self._lock:
            self._templates = value
            self._by_rel = {t.rel: t for t in value}

    # ------------------------------------------------------------------ index
    def _load_index(self) -> None:
        try:
            data = json.loads(self.index_file.read_text(encoding="utf-8"))
            if data.get("version") == INDEX_VERSION and data.get("root") == str(self.root):
                self.templates = [Template(**t) for t in data.get("templates", [])]
        except (OSError, ValueError, TypeError):
            self.templates = []

    def _save_index(self) -> None:
        try:
            self.index_file.parent.mkdir(parents=True, exist_ok=True)
            tmp = self.index_file.with_suffix(".tmp")
            payload = {"version": INDEX_VERSION, "root": str(self.root), "templates": [asdict(t) for t in self.templates]}
            tmp.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")
            os.replace(tmp, self.index_file)
        except OSError:
            log.exception("Could not save the index")

    def set_root(self, root: Path) -> None:
        with self._lock:
            self.root = Path(root)
            self.templates = []
            self._folders = None

    def scan(self) -> bool:
        """Re-reads new/changed files; returns True when the list changed."""
        start = time.perf_counter()
        with self._lock:
            root = self.root
            cached = {t.rel: t for t in self.templates}
        found: list[Template] = []
        reread = 0
        folders = [root]
        if root.is_dir():
            for path, stat in _walk(root, folders):
                rel = path.relative_to(root).as_posix()
                old = cached.get(rel)
                if old and old.size == stat.st_size and abs(old.mtime - stat.st_mtime) < 1e-6:
                    found.append(old)
                    continue
                tpl = _read_template(root, path, stat)
                reread += 1
                if tpl:
                    found.append(tpl)
        found.sort(key=_sort_key)
        with self._lock:
            if root != self.root:
                return False  # the folder changed while scanning
            changed = found != self.templates
            self.templates = found
            self._folders = folders
        if changed:
            self._save_index()
        log.info("Library scan: %d templates, %d read, %.0f ms", len(found), reread, (time.perf_counter() - start) * 1000)
        return changed

    def refresh_one(self, path: Path) -> Template | None:
        """Re-indexes a single file right after the editor saved it."""
        with self._lock:
            rel = path.relative_to(self.root).as_posix()
            kept = [t for t in self.templates if t.rel != rel]
            tpl = _read_template(self.root, path, path.stat()) if path.exists() else None
            if tpl:
                kept.append(tpl)
                kept.sort(key=_sort_key)
            self.templates = kept
            self._folders = None
        self._save_index()
        return tpl

    def remove(self, rel: str) -> None:
        self.remove_many([rel])

    def remove_many(self, rels) -> None:
        gone = set(rels)
        with self._lock:
            self.templates = [t for t in self.templates if t.rel not in gone]
            self._folders = None
        self._save_index()

    def apply_moves(self, mapping: dict[str, str]) -> None:
        """Updates the index after files were moved (old rel -> new rel), without a full scan."""
        if not mapping:
            return
        with self._lock:
            root = self.root
            kept = [t for t in self.templates if t.rel not in mapping]
            known = {t.rel for t in kept}
            for new in mapping.values():
                path = root / new
                if new in known or not path.is_file():
                    continue
                tpl = _read_template(root, path, path.stat())
                if tpl:
                    kept.append(tpl)
                    known.add(new)
            kept.sort(key=_sort_key)
            self.templates = kept
            self._folders = None
        self._save_index()

    def get(self, rel: str) -> Template | None:
        with self._lock:
            return self._by_rel.get(rel)

    def categories(self) -> list[str]:
        with self._lock:
            return sorted({t.category for t in self.templates if t.category}, key=fold)

    def folders(self, *, cached: bool = False) -> list[Path]:
        """The library folder and every folder in it.

        ``cached`` = as found by the last scan: walking a cloud drive can take seconds, too long for the UI.
        """
        if cached and self._folders is not None:
            return list(self._folders)
        out = [self.root]
        if self.root.is_dir():
            for dirpath, dirnames, _ in os.walk(self.root):
                dirnames[:] = [d for d in dirnames if not _skip_dir(d)]
                out.extend(Path(dirpath) / d for d in dirnames)
        self._folders = list(out)
        return out

    def forget_folders(self) -> None:
        """Folders were added, moved or removed by the app: the next ``folders()`` looks again."""
        self._folders = None

    # ------------------------------------------------------------------ search
    def search(self, query: str, *, category: str | None = None, sort: str = "smart", limit: int = 500) -> list[Template]:
        return self.search_info(query, category=category, sort=sort, limit=limit)[0]

    def search_info(self, query: str, *, category: str | None = None, sort: str = "smart",
                    limit: int = 500) -> tuple[list[Template], bool]:
        """(templates, approximate). All words must match; what matches counts more than usage.

        A single word also matches the initials of a name ("rd" finds "Reply - delay"). When nothing contains
        the words, names, tags and categories within a typo or two are returned and ``approximate`` is True.
        """
        words = fold(query).split()
        with self._lock:
            items = self.templates
        if category == "★":  # favourites
            items = [t for t in items if self.usage.favourite(t.rel)]
        elif category:
            items = [t for t in items if t.category == category or t.category.startswith(category + "/")]
        initials = words[0] if len(words) == 1 and 2 <= len(words[0]) <= 6 else None
        found = [(t, _match_score(t, words, initials)) for t in items
                 if all(w in t.search for w in words) or (initials and t.keys.initials.startswith(initials))]
        approximate = False
        if words and not found:
            found = [(t, -float(d)) for t in items if (d := _typo_distance(t, words)) is not None]
            approximate = bool(found)
        if sort == "smart":
            now = time.time()
            weight = 0.25 if words else 1.0  # while searching, usage only orders equally good matches
            found = [(t, score + weight * self._usage_score(t.rel, now)) for t, score in found]
        if sort == "smart" or words:
            found.sort(key=lambda ts: (-ts[1], ts[0].keys.category, ts[0].keys.name))
        elif sort == "recent":
            found.sort(key=lambda ts: (-self.usage.last(ts[0].rel), ts[0].keys.category, ts[0].keys.name))
        return [t for t, _ in found[:limit]], approximate

    def _usage_score(self, rel: str, now: float) -> float:
        entry = self.usage.data.get(rel)
        if not entry:
            return 0.0
        last = self.usage.last(rel)
        return ((20 if entry.get("fav") else 0) + min(self.usage.count(rel), 50) * 0.4
                + (max(0.0, 10 - (now - last) / 86400) if last else 0.0))


def _sort_key(t: Template) -> tuple[str, str]:
    return t.keys.category, t.keys.name


def _match_score(t: Template, words: list[str], initials: str | None) -> float:
    if not words:
        return 0.0
    k = t.keys
    score = 0.0
    for w in words:
        if k.abbreviation == w:
            score += 100
        if k.name.startswith(w):
            score += 45
        elif w in k.words:
            score += 35  # a whole word of the name, a tag or the category
        elif w in k.name:
            score += 30
        elif any(w in tag for tag in k.tags):
            score += 15
        elif w in k.category:
            score += 13
    if initials and k.initials.startswith(initials):
        score += 32
    return score


def _typo_distance(t: Template, words: list[str]) -> int | None:
    """Total typos when every word is close to a word of the template (or contained in it), else None."""
    total = 0
    for w in words:
        if w in t.search:
            continue
        allowed = 0 if len(w) < 4 else 1 if len(w) < 8 else 2
        best = min((_edits(w, c, allowed) for c in t.keys.words), default=allowed + 1) if allowed else 1
        if best > allowed:
            return None
        total += best
    return total


def _edits(typed: str, word: str, limit: int) -> int:
    """Typos between ``typed`` and the start of ``word`` (the word may still be unfinished), at most ``limit`` + 1.

    A typo = a wrong, missing or extra letter, or two swapped ones.
    """
    word = word[:len(typed) + limit]
    if len(typed) - len(word) > limit:
        return limit + 1
    before: list[int] = []
    prev = list(range(len(word) + 1))
    for i, a in enumerate(typed, 1):
        row = [i]
        for j, b in enumerate(word, 1):
            cost = min(prev[j] + 1, row[j - 1] + 1, prev[j - 1] + (a != b))
            if i > 1 and j > 1 and a == word[j - 2] and typed[i - 2] == b:
                cost = min(cost, before[j - 2] + 1)
            row.append(cost)
        if min(row) > limit:
            return limit + 1
        before, prev = prev, row
    return min(min(prev), limit + 1)


def _skip_dir(name: str) -> bool:
    return name.startswith(".") or name.endswith(ASSETS_SUFFIX) or name in ("__pycache__", "node_modules")


def _walk(root: Path, folders: list[Path]):
    """Yields (path, stat) of the supported files; adds the sub-folders to ``folders``."""
    stack = [root]
    while stack:
        folder = stack.pop()
        try:
            entries = list(os.scandir(folder))
        except OSError:
            continue
        for entry in entries:
            try:
                if entry.is_dir(follow_symlinks=False):
                    if not _skip_dir(entry.name):
                        stack.append(Path(entry.path))
                        folders.append(stack[-1])
                elif entry.is_file() and not entry.name.startswith((".", "~$")):
                    if Path(entry.name).suffix.lower() in formats.SUPPORTED_EXT:
                        yield Path(entry.path), entry.stat()
            except OSError:
                continue


def safe_name(name: str) -> str:
    """A file name Windows accepts."""
    clean = re.sub(r'[<>:"/\\|?*\x00-\x1f]', "-", name).strip(" .")
    return clean[:120] or "Template"


def unique_path(folder: Path, stem: str, suffix: str) -> Path:
    candidate = folder / f"{stem}{suffix}"
    n = 2
    while candidate.exists():
        candidate = folder / f"{stem} ({n}){suffix}"
        n += 1
    return candidate