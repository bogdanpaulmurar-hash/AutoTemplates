"""Vector icons, stored as SVG fragments so the app needs no image files.

Shapes from Lucide (https://lucide.dev), Copyright (c) Lucide Icons and Contributors, ISC License;
some are derived from Feather (MIT), Copyright (c) Cole Bemis. Full texts: ``docs/THIRD_PARTY.md``.
Every icon sits on a 24 x 24 grid and is drawn with one stroke colour, see ``theme.glyph_icon``.
"""

from __future__ import annotations

# name used in the app: SVG content (Lucide name in the comment)
SHAPES: dict[str, str] = {
    "archive": (  # archive
        '<rect width="20" height="5" x="2" y="3" rx="1"/>'
        '<path d="M4 8v11a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8"/>'
        '<path d="M10 12h4"/>'
    ),
    "bold": (  # bold
        '<path d="M6 12h9a4 4 0 0 1 0 8H7a1 1 0 0 1-1-1V5a1 1 0 0 1 1-1h7a4 4 0 0 1 0 8"/>'
    ),
    "bullets": (  # list
        '<path d="M3 5h.01"/>'
        '<path d="M3 12h.01"/>'
        '<path d="M3 19h.01"/>'
        '<path d="M8 5h13"/>'
        '<path d="M8 12h13"/>'
        '<path d="M8 19h13"/>'
    ),
    "center": (  # text-align-center
        '<path d="M21 5H3"/>'
        '<path d="M17 12H7"/>'
        '<path d="M19 19H5"/>'
    ),
    "check": (  # list-checks
        '<path d="M13 5h8"/>'
        '<path d="M13 12h8"/>'
        '<path d="M13 19h8"/>'
        '<path d="m3 17 2 2 4-4"/>'
        '<path d="m3 7 2 2 4-4"/>'
    ),
    "chevron": (  # chevron-down
        '<path d="m6 9 6 6 6-6"/>'
    ),
    "chevronright": (  # chevron-right
        '<path d="m9 18 6-6-6-6"/>'
    ),
    "chevronup": (  # chevron-up
        '<path d="m18 15-6-6-6 6"/>'
    ),
    "clear": (  # remove-formatting
        '<path d="M4 7V4h16v3"/>'
        '<path d="M5 20h6"/>'
        '<path d="M13 4 8 20"/>'
        '<path d="m15 15 5 5"/>'
        '<path d="m20 15-5 5"/>'
    ),
    "clipboard": (  # clipboard-paste
        '<path d="M12 14h8"/>'
        '<path d="M16 4h2a2 2 0 0 1 2 2v2.37"/>'
        '<path d="m17 17 3-3-3-3"/>'
        '<path d="M8 4H6a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-.37"/>'
        '<rect x="8" y="2" width="8" height="4" rx="1"/>'
    ),
    "close": (  # x
        '<path d="M18 6 6 18"/>'
        '<path d="m6 6 12 12"/>'
    ),
    "code": (  # code-xml
        '<path d="m18 16 4-4-4-4"/>'
        '<path d="m6 8-4 4 4 4"/>'
        '<path d="m14.5 4-5 16"/>'
    ),
    "color": (  # baseline
        '<path d="M4 20h16"/>'
        '<path d="m6 16 6-12 6 12"/>'
        '<path d="M8 12h8"/>'
    ),
    "copy": (  # copy
        '<rect width="14" height="14" x="8" y="8" rx="2" ry="2"/>'
        '<path d="M4 16c-1.1 0-2-.9-2-2V4c0-1.1.9-2 2-2h10c1.1 0 2 .9 2 2"/>'
    ),
    "delete": (  # trash-2
        '<path d="M10 11v6"/>'
        '<path d="M14 11v6"/>'
        '<path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6"/>'
        '<path d="M3 6h18"/>'
        '<path d="M8 6V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"/>'
    ),
    "doc": (  # file-type
        '<path d="M6 22a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h8a2.4 2.4 0 0 1 1.704.706l3.588 3.588A2.4 2.4 0 0 1 20 '
        '8v12a2 2 0 0 1-2 2z"/>'
        '<path d="M14 2v5a1 1 0 0 0 1 1h5"/>'
        '<path d="M11 18h2"/>'
        '<path d="M12 12v6"/>'
        '<path d="M9 13v-.5a.5.5 0 0 1 .5-.5h5a.5.5 0 0 1 .5.5v.5"/>'
    ),
    "edit": (  # square-pen
        '<path d="M12 3H5a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2v-7"/>'
        '<path d="M18.375 2.625a1 1 0 0 1 3 3l-9.013 9.014a2 2 0 0 1-.853.505l-2.873.84a.5.5 0 0 '
        '1-.62-.62l.84-2.873a2 2 0 0 1 .506-.852z"/>'
    ),
    "editor": (  # panel-left
        '<rect width="18" height="18" x="3" y="3" rx="2"/>'
        '<path d="M9 3v18"/>'
    ),
    "external": (  # external-link
        '<path d="M15 3h6v6"/>'
        '<path d="M10 14 21 3"/>'
        '<path d="M18 13v6a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h6"/>'
    ),
    "folder": (  # folder
        '<path d="M20 20a2 2 0 0 0 2-2V8a2 2 0 0 0-2-2h-7.9a2 2 0 0 1-1.69-.9L9.6 3.9A2 2 0 0 0 7.93 3H4a2 2 '
        '0 0 0-2 2v13a2 2 0 0 0 2 2Z"/>'
    ),
    "groups": (  # layout-list
        '<rect width="7" height="7" x="3" y="3" rx="1"/>'
        '<rect width="7" height="7" x="3" y="14" rx="1"/>'
        '<path d="M14 4h7"/>'
        '<path d="M14 9h7"/>'
        '<path d="M14 15h7"/>'
        '<path d="M14 20h7"/>'
    ),
    "help": (  # circle-question-mark
        '<circle cx="12" cy="12" r="10"/>'
        '<path d="M9 9.5a3 2.5 0 0 1 6 0c0 2-2 2-3 3.5"/>'
        '<path d="M12 17h.01"/>'
    ),
    "highlight": (  # highlighter
        '<path d="m9 11-6 6v3h9l3-3"/>'
        '<path d="m22 12-4.6 4.6a2 2 0 0 1-2.8 0l-5.2-5.2a2 2 0 0 1 0-2.8L14 4"/>'
    ),
    "history": (  # history
        '<path d="M3 12a9 9 0 1 0 9-9 9.75 9.75 0 0 0-6.74 2.74L3 8"/>'
        '<path d="M3 3v5h5"/>'
        '<path d="M12 7v5l4 2"/>'
    ),
    "image": (  # image
        '<rect width="18" height="18" x="3" y="3" rx="2" ry="2"/>'
        '<circle cx="9" cy="9" r="2"/>'
        '<path d="m21 15-3.086-3.086a2 2 0 0 0-2.828 0L6 21"/>'
    ),
    "import": (  # import
        '<path d="M12 3v12"/>'
        '<path d="m8 11 4 4 4-4"/>'
        '<path d="M8 5H4a2 2 0 0 0-2 2v10a2 2 0 0 0 2 2h16a2 2 0 0 0 2-2V7a2 2 0 0 0-2-2h-4"/>'
    ),
    "inbox": (  # folder-open
        '<path d="m6 14 1.5-2.9A2 2 0 0 1 9.24 10H20a2 2 0 0 1 1.94 2.5l-1.54 6a2 2 0 0 1-1.95 1.5H4a2 2 0 0 '
        '1-2-2V5a2 2 0 0 1 2-2h3.9a2 2 0 0 1 1.69.9l.81 1.2a2 2 0 0 0 1.67.9H18a2 2 0 0 1 2 2v2"/>'
    ),
    "indent": (  # list-indent-increase
        '<path d="M21 5H11"/>'
        '<path d="M21 12H11"/>'
        '<path d="M21 19H11"/>'
        '<path d="m3 8 4 4-4 4"/>'
    ),
    "info": (  # info
        '<circle cx="12" cy="12" r="10"/>'
        '<path d="M12 16v-4"/>'
        '<path d="M12 8h.01"/>'
    ),
    "insert": (  # corner-down-left
        '<path d="M20 4v7a4 4 0 0 1-4 4H4"/>'
        '<path d="m9 10-5 5 5 5"/>'
    ),
    "italic": (  # italic
        '<line x1="19" x2="10" y1="4" y2="4"/>'
        '<line x1="14" x2="5" y1="20" y2="20"/>'
        '<line x1="15" x2="9" y1="4" y2="20"/>'
    ),
    "justify": (  # text-align-justify
        '<path d="M3 5h18"/>'
        '<path d="M3 12h18"/>'
        '<path d="M3 19h18"/>'
    ),
    "keyboard": (  # keyboard
        '<path d="M10 8h.01"/>'
        '<path d="M12 12h.01"/>'
        '<path d="M14 8h.01"/>'
        '<path d="M16 12h.01"/>'
        '<path d="M18 8h.01"/>'
        '<path d="M6 8h.01"/>'
        '<path d="M7 16h10"/>'
        '<path d="M8 12h.01"/>'
        '<rect width="20" height="16" x="2" y="4" rx="2"/>'
    ),
    "left": (  # text-align-start
        '<path d="M21 5H3"/>'
        '<path d="M15 12H3"/>'
        '<path d="M17 19H3"/>'
    ),
    "library": (  # library
        '<path d="m16 6 4 14"/>'
        '<path d="M12 6v14"/>'
        '<path d="M8 8v12"/>'
        '<path d="M4 4v16"/>'
    ),
    "link": (  # link
        '<path d="m11 6 1.5-1.5a5 5 0 0 1 8.415 3.51A5 5 0 0 1 19.5 11.5L18 13"/>'
        '<path d="m13 18-1.5 1.5a5 5 0 0 1-8.415-3.51A5 5 0 0 1 4.5 12.5L6 11"/>'
        '<path d="m9 15 6-6"/>'
    ),
    "mail": (  # mail
        '<path d="m22 7-8.991 5.727a2 2 0 0 1-2.009 0L2 7"/>'
        '<rect x="2" y="4" width="20" height="16" rx="2"/>'
    ),
    "markdown": (  # file-text
        '<path d="M6 22a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h8a2.4 2.4 0 0 1 1.704.706l3.588 3.588A2.4 2.4 0 0 1 20 '
        '8v12a2 2 0 0 1-2 2z"/>'
        '<path d="M14 2v5a1 1 0 0 0 1 1h5"/>'
        '<path d="M10 9H8"/>'
        '<path d="M16 13H8"/>'
        '<path d="M16 17H8"/>'
    ),
    "monitor": (  # monitor
        '<rect width="20" height="14" x="2" y="3" rx="2"/>'
        '<line x1="8" x2="16" y1="21" y2="21"/>'
        '<line x1="12" x2="12" y1="17" y2="21"/>'
    ),
    "move": (  # folder-input
        '<path d="M2 13h8"/>'
        '<path d="M2 9V5a2 2 0 0 1 2-2h3.9a2 2 0 0 1 1.69.9l.81 1.2a2 2 0 0 0 1.67.9H20a2 2 0 0 1 2 2v10a2 2 '
        '0 0 1-2 2H4a2 2 0 0 1-2-2v-1"/>'
        '<path d="m7 16 3-3-3-3"/>'
    ),
    "new": (  # plus
        '<path d="M5 12h14"/>'
        '<path d="M12 5v14"/>'
    ),
    "note": (  # notebook-pen
        '<path d="M13.4 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-7.4"/>'
        '<path d="M2 6h4"/>'
        '<path d="M2 10h4"/>'
        '<path d="M2 14h4"/>'
        '<path d="M2 18h4"/>'
        '<path d="M21.378 5.626a1 1 0 1 0-3.004-3.004l-5.01 5.012a2 2 0 0 0-.506.854l-.837 2.87a.5.5 0 0 0 '
        '.62.62l2.87-.837a2 2 0 0 0 .854-.506z"/>'
    ),
    "numbers": (  # list-ordered
        '<path d="M11 5h10"/>'
        '<path d="M11 12h10"/>'
        '<path d="M11 19h10"/>'
        '<path d="M4 4h1v5"/>'
        '<path d="M4 9h2"/>'
        '<path d="M6.5 20H3.4c0-1 2.6-1.925 2.6-3.5a1.5 1.5 0 0 0-2.6-1.02"/>'
    ),
    "onenote": (  # book-open-text
        '<path d="M12 5v16"/>'
        '<path d="M16 13h2"/>'
        '<path d="M16 9h2"/>'
        '<path d="M20.001 19A2 2 0 0 0 22 17V5a2 2 0 0 0-1.999-2L16 3.002A5 5 0 0 0 12 5a5 5 0 0 0-4-2H4a2 2 '
        '0 0 0-2 2v12a2 2 0 0 0 1.999 2H8a5 5 0 0 1 4 2 5 5 0 0 1 4-2z"/>'
        '<path d="M6 13h2"/>'
        '<path d="M6 9h2"/>'
    ),
    "outdent": (  # list-indent-decrease
        '<path d="M21 5H11"/>'
        '<path d="M21 12H11"/>'
        '<path d="M21 19H11"/>'
        '<path d="m7 8-4 4 4 4"/>'
    ),
    "pin": (  # pin
        '<path d="M12 17v5"/>'
        '<path d="M9 10.76a2 2 0 0 1-1.11 1.79l-1.78.9A2 2 0 0 0 5 15.24V16a1 1 0 0 0 1 1h12a1 1 0 0 0 '
        '1-1v-.76a2 2 0 0 0-1.11-1.79l-1.78-.9A2 2 0 0 1 15 10.76V7a1 1 0 0 1 1-1 2 2 0 0 0 0-4H8a2 2 0 0 0 '
        '0 4 1 1 0 0 1 1 1z"/>'
    ),
    "plain": (  # type
        '<path d="M12 4v16"/>'
        '<path d="M4 7V5a1 1 0 0 1 1-1h14a1 1 0 0 1 1 1v2"/>'
        '<path d="M9 20h6"/>'
    ),
    "quit": (  # log-out
        '<path d="m16 17 5-5-5-5"/>'
        '<path d="M21 12H9"/>'
        '<path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4"/>'
    ),
    "redo": (  # redo-2
        '<path d="m15 14 5-5-5-5"/>'
        '<path d="M20 9H9.5A5.5 5.5 0 0 0 4 14.5 5.5 5.5 0 0 0 9.5 20H13"/>'
    ),
    "refresh": (  # refresh-cw
        '<path d="M3 12a9 9 0 0 1 9-9 9.75 9.75 0 0 1 6.74 2.74L21 8"/>'
        '<path d="M21 3v5h-5"/>'
        '<path d="M21 12a9 9 0 0 1-9 9 9.75 9.75 0 0 1-6.74-2.74L3 16"/>'
        '<path d="M8 16H3v5"/>'
    ),
    "rename": (  # text-cursor-input
        '<path d="M12 20h-1a2 2 0 0 1-2-2 2 2 0 0 1-2 2H6"/>'
        '<path d="M13 8h7a2 2 0 0 1 2 2v4a2 2 0 0 1-2 2h-7"/>'
        '<path d="M5 16H4a2 2 0 0 1-2-2v-4a2 2 0 0 1 2-2h1"/>'
        '<path d="M6 4h1a2 2 0 0 1 2 2 2 2 0 0 1 2-2h1"/>'
        '<path d="M9 6v12"/>'
    ),
    "resize": (  # scaling
        '<path d="M12 3H5a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2v-7"/>'
        '<path d="M14 15H9v-5"/>'
        '<path d="M16 3h5v5"/>'
        '<path d="M21 3 9 15"/>'
    ),
    "rich": (  # file-pen-line
        '<path d="M14.364 13.634a2 2 0 0 0-.506.854l-.837 2.87a.5.5 0 0 0 .62.62l2.87-.837a2 2 0 0 0 '
        '.854-.506l4.013-4.009a1 1 0 0 0-3.004-3.004z"/>'
        '<path d="M14.487 7.858A1 1 0 0 1 14 7V2"/>'
        '<path d="M20 19.645V20a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h8a2.4 2.4 0 0 1 '
        '1.704.706l2.516 2.516"/>'
        '<path d="M8 18h1"/>'
    ),
    "right": (  # text-align-end
        '<path d="M21 5H3"/>'
        '<path d="M21 12H9"/>'
        '<path d="M21 19H7"/>'
    ),
    "rule": (  # minus
        '<path d="M5 12h14"/>'
    ),
    "save": (  # save
        '<path d="M15.2 3a2 2 0 0 1 1.4.6l3.8 3.8a2 2 0 0 1 .6 1.4V19a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V5a2 2 0 '
        '0 1 2-2z"/>'
        '<path d="M17 21v-7a1 1 0 0 0-1-1H8a1 1 0 0 0-1 1v7"/>'
        '<path d="M7 3v4a1 1 0 0 0 1 1h7"/>'
    ),
    "screenshot": (  # camera
        '<path d="M13.997 4a2 2 0 0 1 1.76 1.05l.486.9A2 2 0 0 0 18.003 7H20a2 2 0 0 1 2 2v9a2 2 0 0 1-2 '
        '2H4a2 2 0 0 1-2-2V9a2 2 0 0 1 2-2h1.997a2 2 0 0 0 1.759-1.048l.489-.904A2 2 0 0 1 10.004 4z"/>'
        '<circle cx="12" cy="13" r="3"/>'
    ),
    "search": (  # search
        '<path d="m21 21-4.34-4.34"/>'
        '<circle cx="11" cy="11" r="8"/>'
    ),
    "searchoff": (  # search-x
        '<path d="m13.5 8.5-5 5"/>'
        '<path d="m8.5 8.5 5 5"/>'
        '<circle cx="11" cy="11" r="8"/>'
        '<path d="m21 21-4.3-4.3"/>'
    ),
    "send": (  # send
        '<path d="M10.03 15.76a3 3 0 0 0-1.8-1.8l-5.71-2.08a1 1 0 0 1 .1-1.8l17-7a1 1 0 0 1 1.3 1.3l-7 17a1 '
        '1 0 0 1-1.86-.04z"/>'
        '<path d="M20.7 3.3 9.34 14.66"/>'
    ),
    "settings": (  # settings
        '<path d="M9.671 4.136a2.34 2.34 0 0 1 4.659 0 2.34 2.34 0 0 0 3.319 1.915 2.34 2.34 0 0 1 2.33 '
        '4.033 2.34 2.34 0 0 0 0 3.831 2.34 2.34 0 0 1-2.33 4.033 2.34 2.34 0 0 0-3.319 1.915 2.34 2.34 0 0 '
        '1-4.659 0 2.34 2.34 0 0 0-3.32-1.915 2.34 2.34 0 0 1-2.33-4.033 2.34 2.34 0 0 0 0-3.831A2.34 2.34 0 '
        '0 1 6.35 6.051a2.34 2.34 0 0 0 3.319-1.915"/>'
        '<circle cx="12" cy="12" r="3"/>'
    ),
    "sliders": (  # sliders-horizontal
        '<path d="M10 5H3"/>'
        '<path d="M12 19H3"/>'
        '<path d="M14 3v4"/>'
        '<path d="M16 17v4"/>'
        '<path d="M21 12h-9"/>'
        '<path d="M21 19h-5"/>'
        '<path d="M21 5h-7"/>'
        '<path d="M8 10v4"/>'
        '<path d="M8 12H3"/>'
    ),
    "spacing": (  # list-chevrons-up-down
        '<path d="M3 5h8"/>'
        '<path d="M3 12h8"/>'
        '<path d="M3 19h8"/>'
        '<path d="m15 8 3-3 3 3"/>'
        '<path d="m15 16 3 3 3-3"/>'
    ),
    "star": (  # star
        '<path d="M11.525 2.295a.53.53 0 0 1 .95 0l2.31 4.679a2.12 2.12 0 0 0 1.595 1.16l5.166.756a.53.53 0 '
        '0 1 .294.904l-3.736 3.638a2.12 2.12 0 0 0-.611 1.878l.882 5.14a.53.53 0 0 '
        '1-.771.56l-4.618-2.428a2.12 2.12 0 0 0-1.973 0L6.396 21.01a.53.53 0 0 1-.77-.56l.881-5.139a2.12 '
        '2.12 0 0 0-.611-1.879L2.16 9.795a.53.53 0 0 1 .294-.906l5.165-.755a2.12 2.12 0 0 0 1.597-1.16z"/>'
    ),
    "starfill": (  # star
        '<path fill="currentColor" d="M11.525 2.295a.53.53 0 0 1 .95 0l2.31 4.679a2.12 2.12 0 0 0 1.595 '
        '1.16l5.166.756a.53.53 0 0 1 .294.904l-3.736 3.638a2.12 2.12 0 0 0-.611 1.878l.882 5.14a.53.53 0 0 '
        '1-.771.56l-4.618-2.428a2.12 2.12 0 0 0-1.973 0L6.396 21.01a.53.53 0 0 1-.77-.56l.881-5.139a2.12 '
        '2.12 0 0 0-.611-1.879L2.16 9.795a.53.53 0 0 1 .294-.906l5.165-.755a2.12 2.12 0 0 0 1.597-1.16z"/>'
    ),
    "strike": (  # strikethrough
        '<path d="M16 4H9a3 3 0 0 0-2.83 4"/>'
        '<path d="M14 12a4 4 0 0 1 0 8H6"/>'
        '<line x1="4" x2="20" y1="12" y2="12"/>'
    ),
    "subscript": (  # subscript
        '<path d="m4 5 8 8"/>'
        '<path d="m12 5-8 8"/>'
        '<path d="M20 19h-4c0-1.5.44-2 1.5-2.5S20 15.33 20 14c0-.47-.17-.93-.48-1.29a2.11 2.11 0 0 '
        '0-2.62-.44c-.42.24-.74.62-.9 1.07"/>'
    ),
    "superscript": (  # superscript
        '<path d="m4 19 8-8"/>'
        '<path d="m12 19-8-8"/>'
        '<path d="M20 12h-4c0-1.5.442-2 1.5-2.5S20 8.334 20 7.002c0-.472-.17-.93-.484-1.29a2.105 2.105 0 0 '
        '0-2.617-.436c-.42.239-.738.614-.899 1.06"/>'
    ),
    "table": (  # table
        '<path d="M12 3v18"/>'
        '<rect width="18" height="18" x="3" y="3" rx="2"/>'
        '<path d="M3 9h18"/>'
        '<path d="M3 15h18"/>'
    ),
    "templates": (  # layout-template
        '<rect width="18" height="7" x="3" y="3" rx="1"/>'
        '<rect width="9" height="7" x="3" y="14" rx="1"/>'
        '<rect width="5" height="7" x="16" y="14" rx="1"/>'
    ),
    "text": (  # file-text
        '<path d="M6 22a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h8a2.4 2.4 0 0 1 1.704.706l3.588 3.588A2.4 2.4 0 0 1 20 '
        '8v12a2 2 0 0 1-2 2z"/>'
        '<path d="M14 2v5a1 1 0 0 0 1 1h5"/>'
        '<path d="M10 9H8"/>'
        '<path d="M16 13H8"/>'
        '<path d="M16 17H8"/>'
    ),
    "theme": (  # palette
        '<path d="M12 22a1 1 0 0 1 0-20 10 9 0 0 1 10 9 5 5 0 0 1-5 5h-2.25a1.75 1.75 0 0 0-1.4 '
        '2.8l.3.4a1.75 1.75 0 0 1-1.4 2.8z"/>'
        '<circle cx="13.5" cy="6.5" r=".5" fill="currentColor"/>'
        '<circle cx="17.5" cy="10.5" r=".5" fill="currentColor"/>'
        '<circle cx="6.5" cy="12.5" r=".5" fill="currentColor"/>'
        '<circle cx="8.5" cy="7.5" r=".5" fill="currentColor"/>'
    ),
    "tick": (  # check
        '<path d="M20 6 9 17l-5-5"/>'
    ),
    "underline": (  # underline
        '<path d="M6 4v6a6 6 0 0 0 12 0V4"/>'
        '<line x1="4" x2="20" y1="20" y2="20"/>'
    ),
    "undo": (  # undo-2
        '<path d="M9 14 4 9l5-5"/>'
        '<path d="M4 9h10.5a5.5 5.5 0 0 1 5.5 5.5 5.5 5.5 0 0 1-5.5 5.5H11"/>'
    ),
    "unpin": (  # pin-off
        '<path d="M12 17v5"/>'
        '<path d="M15 9.34V7a1 1 0 0 1 1-1 2 2 0 0 0 0-4H7.89"/>'
        '<path d="m2 2 20 20"/>'
        '<path d="M9 9v1.76a2 2 0 0 1-1.11 1.79l-1.78.9A2 2 0 0 0 5 15.24V16a1 1 0 0 0 1 1h11"/>'
    ),
    "variable": (  # braces
        '<path d="M8 3H7a2 2 0 0 0-2 2v5a2 2 0 0 1-2 2 2 2 0 0 1 2 2v5c0 1.1.9 2 2 2h1"/>'
        '<path d="M16 21h1a2 2 0 0 0 2-2v-5c0-1.1.9-2 2-2a2 2 0 0 1-2-2V5a2 2 0 0 0-2-2h-1"/>'
    ),
}


def svg(name: str, color: str, *, width: float = 2.0) -> bytes:
    """A complete SVG document of one icon in the given colour."""
    body = SHAPES[name].replace("currentColor", color)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="{color}" '
            f'stroke-width="{width:g}" stroke-linecap="round" stroke-linejoin="round">{body}</svg>').encode()
