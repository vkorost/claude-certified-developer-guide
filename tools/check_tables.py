"""Find a table row that got detached from its table by a blank line.

WHY THIS EXISTS. Pull request #1 (merged 2026-10-16, "Fix four table rows
rendered as plain text") repaired four of these, one each in chapters 7, 9, 15
and 19: the last row of a "How Wrong Answers Are Built" table sat behind a blank
line, so GitHub and pandoc both rendered it as a paragraph of literal pipe
characters instead of a table row. The repair deleted four blank lines and
changed no word.

That makes it the dangerous kind of defect: invisible when you read the markdown
source, invisible to every word-level check, and visible only on a rendered page.
A fix with no instrument is a comment, so this is the instrument. Run it after
any pass that adds table rows or inserts sections near a table.

A `|`-line that follows a blank line is legitimate ONLY when it opens a new
table, which in GitHub-flavored markdown means the next line is a delimiter row
(`|---|---|`). Anything else is an orphan.

Usage:  python tools/check_tables.py book/chapters
Exit:   0 clean, 1 orphans found, 2 bad usage.
"""
import io
import os
import re
import sys

DELIM = re.compile(r"^\s*\|?\s*:?-{2,}:?\s*(\|\s*:?-{2,}:?\s*)*\|?\s*$")


def is_row(line):
    s = line.strip()
    return s.startswith("|") and s.count("|") >= 2


def orphans(path):
    lines = io.open(path, encoding="utf-8").read().split("\n")
    found = []
    in_fence = False
    for i, line in enumerate(lines):
        if line.lstrip().startswith("```"):
            in_fence = not in_fence
            continue
        if in_fence or not is_row(line):
            continue
        prev = lines[i - 1] if i > 0 else ""
        if prev.strip() != "":
            continue                      # attached to something above
        nxt = lines[i + 1] if i + 1 < len(lines) else ""
        if DELIM.match(nxt):
            continue                      # legitimately opens a new table
        found.append((i + 1, line.strip()))
    return found


def main(argv):
    if not argv:
        print(__doc__)
        return 2
    targets = []
    for a in argv:
        if os.path.isdir(a):
            targets += [os.path.join(a, f) for f in sorted(os.listdir(a))
                        if f.endswith(".md")]
        else:
            targets.append(a)
    if not targets:
        print("check_tables: NOTHING TO SCAN. %d path(s) given, 0 files read."
              % len(argv), file=sys.stderr)
        return 2
    total = 0
    for p in targets:
        for ln, text in orphans(p):
            total += 1
            print("  %s:%d  detached row: %s"
                  % (p.replace("\\", "/"), ln, text[:90]))
    name = os.path.basename(__file__)
    print("%s: read %d file(s), %d detached row(s)" % (name, len(targets), total))
    print("""
COVERS:        a table row separated from its table by a blank line, which
               renders as a paragraph of literal pipe characters.
DOES NOT COVER: a malformed row with the wrong number of cells, a table whose
               header does not match its body, a row whose CONTENT is wrong, or
               anything about how the table looks once it does render. Render a
               page and look at it.""")
    return 1 if total else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
