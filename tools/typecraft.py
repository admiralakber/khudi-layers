"""A small Unicode composing stick. Read an ordered list of text and figure blocks."""
from __future__ import annotations

import argparse
import json
import math
import os
import re
import sys
import unicodedata as ud
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LETTERS = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz"
BOLD = str.maketrans(LETTERS + "0123456789", "".join(chr(0x1D5D4+i) for i in range(52)) +
                     "".join(chr(0x1D7EC+i) for i in range(10)))
CAPS = str.maketrans(LETTERS, "ᴀʙᴄᴅᴇꜰɢʜɪᴊᴋʟᴍɴᴏᴘqʀꜱᴛᴜᴠᴡxʏᴢ" * 2)
# Protect whole tokens, including combining sequences, script changes and literal maths.
PROTECT = re.compile(r"```[\s\S]*?```|`[^`]*`|\$[^$\n]*\$|\S*(?:[:/=@#]|www\.)\S*|\S+")
MARKS = {
    "rules": "─━═┄┈",
    "arrows": "→←↑↓↳↪⇢⇄⇒↔",
    "bullets": "·•◦‣⁃∙–◇◆",
    "notes": "※†‡§¶⁂❦",
    "shading": "░▒▓█▌",
    "plots": "▁▂▃▄▅▆▇█",
    "lines": "┌┐└┘├┤┬┴┼│╭╮╰╯",
    "maths": "≈≠≤≥±∑∫∂√πλμΔ∞∴×÷∕",
    "numbers": "①②③④⑤⑥⑦⑧⑨⑩",
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def style_text(text, mapping=BOLD):
    def token(m):
        word = m[0]
        # Keep typography around a word without splitting accents or mixed scripts.
        if not all(c.isascii() or c in "‘’“”«»…–—" for c in word):
            return word
        if any(c in word for c in "`$:/=@#_^+<>\\") or "www." in word:
            return word
        return word.translate(mapping)
    if re.search(r"\s[=+*/<>-]\s|[∫∑√≈≠≤≥×÷]", text):
        return text
    return PROTECT.sub(token, text)


def cells(text):
    """A terminal estimate. Font fallback and complex scripts need a real preview."""
    return sum(0 if ud.category(c) in ("Mn", "Me", "Cf") else
               2 if ud.east_asian_width(c) in "WF" else 1 for c in text)


def percent(n, total):
    # Round the display to a tenth independently of bar rounding. Keep raw counts.
    tenths = (2000 * n + total) // (2 * total)
    if n and not tenths:
        return "<0.1%"
    if n < total and tenths == 1000:
        return ">99.9%"
    return str(tenths // 10) + (f".{tenths % 10}" if tenths % 10 else "") + "%"


def count(n, minimum=0):
    require(type(n) is int and n >= minimum, f"expected an integer ≥ {minimum}, got {n!r}")
    return n


def bar(n, total, width, ink):
    # Round to the nearest half-cell. Exact ties go up.
    halves = (4 * n * width + total) // (2 * total)
    whole, half = divmod(halves, 2)
    return ink[0] * whole + ink[1] * half + ink[2] * (width - whole - half)


def note(text, style):
    return (style["note"] + " " if style["note"] else "") + (style_text(text, CAPS) if style["caps"] else text)


def chart(block, style, width):
    rows, total = block["chart"], count(block["total"], 1)
    require(isinstance(rows, list) and rows and isinstance(block["unit"], str) and block["unit"].strip(), "supply rows and a unit")
    focus = block.get("focus")
    if focus is not None:
        require(count(focus) < len(rows), "focus must be a row index")
    require("note" not in block or focus is not None, "attach a note to a focus row")
    require(all(isinstance(r, list) and len(r) == 2 for r in rows), "use [label, count] for each row")
    used = sum(count(n) for _, n in rows)
    require(used == total, f"counts total {used} of {total} {block['unit']}. Check missing or overlapping categories.")
    size = min(count(block.get("width", 25), 1), width)
    lines = []
    for i, (name, n) in enumerate(rows):
        require(isinstance(name, str) and name.strip(), "missing row label")
        label = f"{percent(n,total)} ({n}) — {name}"
        active = i == focus
        lines.append(style_text(label) if active and style["heading"] == "bold" else label)
        ink = style["focus" if active else "ink"]
        if ink:
            lines.append(bar(n, total, size, ink))
        if active and "note" in block:
            lines.append(note(block["note"], style))
    return "\n".join(lines)


def table(rows, width, grid):
    require(rows and rows[0] and len(rows) > 1, "a table needs headings and rows")
    require(all(isinstance(r, list) and len(r) == len(rows[0]) for r in rows), "unequal table rows")
    require(all(v is not None for r in rows for v in r), "label unknown values explicitly")
    data = [[str(v) for v in r] for r in rows]
    widths = [max(map(cells, col)) for col in zip(*data)]
    # Grid alignment only where one printable glyph reliably occupies one cell.
    if grid and sum(widths) + 3 * len(widths) + 1 <= width and all(
            s.isascii() and s.isprintable() for r in data for s in r):
        def line(left, join, right):
            return left + join.join("─" * (w + 2) for w in widths) + right

        def row(r):
            return "│ " + " │ ".join(s.ljust(w) if i == 0 else s.rjust(w)
                                    for i, (s, w) in enumerate(zip(r, widths))) + " │"
        return "\n".join([line("┌", "┬", "┐"), row(data[0]), line("├", "┼", "┤"),
                          *map(row, data[1:]), line("└", "┴", "┘")])
    return "\n".join(" · ".join(f"{k} {v}" for k, v in zip(data[0], r)) for r in data[1:])


def timeline(block, width, grid, plain, bold):
    total = count(block["people"], 1)
    rows = []
    for label, people, items in block["timeline"]:
        require(count(people) <= total and count(items) >= people and bool(people) == bool(items),
                "check active people and contributions")
        rows.append((str(label), f"{percent(people,total)} ({items})"))
    require(rows, "empty timeline")
    slots = [max(cells(k), cells(v)) for k, v in rows]
    if grid and sum(slots) + 3 * (len(slots)-1) <= width and all(k.isascii() for k, _ in rows):
        return "\n".join(sep.join(row[i].center(w) for row, w in zip(rows, slots)).rstrip()
                          for i, sep in enumerate([" ─ ", "   "]))
    entries = [f"{style_text(k) if bold else k}  {v}" for k, v in rows]
    joined = " → ".join(entries)
    return joined if not plain and cells(joined) <= width else "\n".join(entries)


def tree(node, grid, prefix=""):
    if isinstance(node, str):
        return [prefix + node]
    name, children = node
    require(isinstance(name, str) and isinstance(children, list), "use [name, children] for a branch")
    if not grid:
        return [line for child in children for line in tree(child, False, prefix + name + " → ")] or [prefix + name]
    lines = [name]
    for i, child in enumerate(children):
        last = i == len(children)-1
        branch = tree(child, True)
        lines.append(("└─ " if last else "├─ ") + branch[0])
        lines.extend(("   " if last else "│  ") + line for line in branch[1:])
    return lines


def spark(values, width, plain):
    require(isinstance(values, list) and values and all(type(n) in (int, float) and math.isfinite(n) for n in values),
            "spark needs finite values")
    low, high = min(values), max(values)
    out = ", ".join(map(str, values))
    if not plain and len(values) <= width:
        marks = "".join(MARKS["plots"][round(7 * (x-low) / (high-low or 1))] for x in values)
        out = marks + "\n" + out
    return out


def block_text(b, style, layout, width):
    if isinstance(b, str):
        return b
    grid, plain = layout == "grid", layout == "plain"
    kinds = set(b).intersection("text heading emphasis note rule link list chart timeline table spark tree art math".split())
    if "chart" in kinds:
        kinds.discard("note")
    require(len(kinds) == 1, "choose one block type")
    key = kinds.pop()
    value = b[key]
    if key in ("text", "math"):
        return value
    if key == "heading":
        return style_text(value) if style["heading"] == "bold" else style["heading"].replace("{}", value)
    if key == "emphasis":
        return style_text(value) if style["heading"] == "bold" else value
    if key == "rule":
        return style["rule"][:width]
    if key == "note":
        return note(value, style)
    if key == "link":
        return value if plain else (style["link"] + " " + (style_text(value) if style["heading"] == "bold" else value)).lstrip()
    if key == "list":
        require(isinstance(value, list), "use a list of items")
        mark = "-" if plain else b.get("marker", style["bullet"])
        require(isinstance(mark, str) and mark.isprintable() and mark.strip(), "use a visible list marker")
        return "\n".join(mark + " " + item for item in value)
    if key == "chart":
        return chart(b, style, width)
    if key == "timeline":
        return timeline(b, width, grid, plain, style["heading"] == "bold")
    if key == "table":
        return table(value, width, grid)
    if key == "spark":
        require(b.get("caption"), "label the sparkline and its units")
        return spark(value, width, plain)
    if key == "tree":
        lines = tree(value, grid)
        return "\n".join(lines if max(map(cells, lines)) <= width else tree(value, False))
    if key == "art":
        return value if grid and max(map(cells, value.splitlines())) <= width else b["alt"]


def palette(name):
    path = ROOT / "styles" / (name + ".json")
    require(path.parent == ROOT / "styles" and path.is_file(), f"unknown style {name}")
    style = json.loads(path.read_text(encoding="utf-8"))
    require(all(len(style[k]) in (0, 3) for k in ("ink", "focus")), "use three ink symbols")
    require(style["heading"] == "bold" or "{}" in style["heading"], "heading needs {}")
    return style


def render(blocks, style="admiralakber", layout="flow", width=32):
    require(8 <= width <= 240, "width must be 8 to 240 cells")
    require(layout in ("plain", "flow", "grid"), "unknown layout")
    if isinstance(blocks, dict):
        if layout == "plain":
            require(isinstance(blocks.get("original"), str), "supply the original text")
            return blocks["original"]
        blocks = blocks["blocks"]
    require(isinstance(blocks, list), "use an array of blocks")
    settings = palette("letter" if layout == "plain" else style)
    if layout == "plain":
        settings["bullet"] = "-"
    parts = []
    for b in blocks:
        text = block_text(b, settings, layout, width)
        if isinstance(b, dict) and b.get("caption"):
            text += "\n" + b["caption"]
        require(isinstance(text, str), "expected text")
        if text:
            parts.append(text)
    return "\n\n".join(parts)


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def configure(args):
    """Store only explicit choices, per posting context, in the active Khudi profile."""
    data = os.environ.get("KHUDI_LAYER_DATA")
    require(data or not args.settings, "run settings through khudi run typecraft")
    require(re.fullmatch(r"[a-z0-9_-]+", args.context), "use a short context name")
    path = Path(data) / (args.context + ".json") if data else None
    state = read_json(path) if path and path.exists() else {}
    previous = dict(state.get("presets", {}))
    presets = dict(previous)
    options = {"style": args.style, "layout": args.layout, "width": args.width}
    overrides = {k: v for k, v in options.items() if v is not None}
    settings = {"style": "admiralakber", "layout": "flow", "width": 32}
    if args.preset:
        require(args.preset in presets, "unknown preset")
    settings.update(presets.get(args.preset or "default", {}))
    settings.update(overrides)
    palette(settings["style"])
    require(8 <= settings["width"] <= 240, "width must be 8 to 240 cells")
    if not args.settings:
        return settings
    action, *names = args.settings
    require(len(names) == (1 if action in ("save", "reset") else 0), "save and reset take one name")
    if action == "show":
        print(json.dumps(presets, ensure_ascii=False, indent=2))
        return
    if action == "forget":
        path.unlink(missing_ok=True)
        print(f"Cleared Typecraft settings for {args.context}.")
        return
    if action == "save":
        require(names[0] != "default", "use --settings default to change the default")
        presets[names[0]] = settings
    elif action == "default":
        presets["default"] = settings
    elif action == "reset":
        require(names[0] in presets, "unknown preset")
        del presets[names[0]]
    elif action == "undo":
        require("previous" in state, "nothing to undo")
        presets = state["previous"]
    else:
        raise ValueError("choose save, default, show, reset, undo or forget")
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps({"presets": presets, "previous": previous}), encoding="utf-8")
    tmp.replace(path)
    print(f"Saved Typecraft settings for {args.context}. " + json.dumps(presets))


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    task = cli.add_mutually_exclusive_group()
    task.add_argument("--file", type=Path, help="JSON document, otherwise stdin")
    task.add_argument("--sample", choices=[p.stem for p in sorted((ROOT / "specimens").glob("*.json"))])
    task.add_argument("--symbols", nargs="?", const="", help="find symbols by name, use or glyph")
    task.add_argument("--book", action="store_true")
    task.add_argument("--settings", nargs="+", metavar="ACTION", help="save NAME, default, show, reset NAME, undo, forget")
    cli.add_argument("--context", default="personal")
    cli.add_argument("--preset")
    cli.add_argument("--style", help="palette name, e.g. terminal for simple lettering and bars")
    cli.add_argument("--layout", choices=["plain", "flow", "grid"])
    cli.add_argument("--width", type=int)
    cli.add_argument("--typeset", action="store_true", help="require a visible treatment for this draft")
    cli.add_argument("--linkedin", action="store_true", help="protect blank lines in a LinkedIn copy with U+200B")
    cli.add_argument("--check", action="store_true", help="counts and estimated cell widths on stderr")
    args = cli.parse_args()
    try:
        if args.typeset or args.linkedin:
            require(not (args.book or args.settings or args.symbols is not None),
                    "use --typeset or --linkedin with a draft or sample")
        if args.symbols is not None:
            query = args.symbols.casefold().strip()
            if query in ("dot point", "dot points"):
                query = "bullets"
            if query == "directions":
                query = "arrows"
            for use, marks in MARKS.items():
                for glyph in marks:
                    label = f"{glyph}  U+{ord(glyph):04X}  {ud.name(glyph).lower()} · {use}"
                    if query in label.casefold():
                        print(label)
            return
        opts = configure(args)
        if args.settings:
            return
        if args.book:
            print("Current selection", *opts.values())
            for name in ("night", "essay", "windows", "signal"):
                print(f"\n── {name} ──\n")
                print(render(read_json(ROOT / "specimens" / (name+".json")), **opts))
            for style in sorted((ROOT / "styles").glob("*.json")):
                if style.stem != opts["style"]:
                    print(f"\n── {style.stem} ──\n")
                    print(render(read_json(ROOT / "specimens/night.json"), style.stem, "flow", opts["width"]))
            return
        if args.sample:
            doc = read_json(ROOT / "specimens" / (args.sample + ".json"))
        else:
            doc = read_json(args.file) if args.file else json.load(sys.stdin)
        result = render(doc, **opts)
        if args.typeset:
            blocks = doc["blocks"] if isinstance(doc, dict) else doc
            require(opts["layout"] != "plain" and result.split() != render(blocks, layout="plain", width=opts["width"]).split(),
                    "No visible treatment. Choose emphasis, a heading, a mark or a figure. For plain text omit --typeset.")
        if args.linkedin:
            require(opts["layout"] != "plain", "omit --linkedin for the original or use --layout flow for a LinkedIn copy")
            # Protect empty lines only after checking for a visible treatment.
            result = re.sub(r"(?<=\n)(?=\r?\n)", "\u200b", result)
        if args.check:
            over = [i for i, line in enumerate(result.splitlines(), 1) if cells(line) > opts["width"]]
            print(f"{len(result)} code points, {len(result.encode('utf-16-le'))//2} UTF-16 units. "
                  f"Lines over {opts['width']} estimated cells: {over}", file=sys.stderr)
        sys.stdout.write(result)
    except (ValueError, TypeError, KeyError, OSError, IndexError, OverflowError) as e:
        cli.error(f"check the document or settings ({e})")


if __name__ == "__main__":
    main()
