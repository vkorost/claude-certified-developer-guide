"""Balance each chapter's <sup>[N]</sup> markers against its endnote definitions.

WHY THIS EXISTS. The book-pitfalls corpus records, as its Failure 1, eight
chapters and 25,000 words shipped with no citations at all behind five green
gates: "a floor item with no instrument is a comment." The requirement was
written down in three places and none of them fired, because every gate
inspected what was on the page and none asked what was missing from it.

Adding a section to a finished chapter is exactly the move that produces that
defect: the prose arrives, the marker goes in, and the endnote at the foot of the
chapter is the thing nobody scrolls down to add. So this reports, per chapter:

  * a marker with no matching definition   (the citation points nowhere)
  * a definition with no matching marker   (an orphan at the foot)
  * markers or definitions out of sequence (renumbering went wrong)
  * a definition carrying no URL           (not checkable by a reader)

Usage:  python tools/check_endnotes.py book/chapters
Exit:   0 clean, 1 defects found, 2 bad usage.
"""
import io
import os
import re
import sys

MARKER = re.compile(r"<sup>\[(\d+)\]</sup>")
DEFN = re.compile(r"^(\d+)\.\s+(.*)$")
ENDNOTE_HEAD = re.compile(r"^##\s+Endnotes", re.I)
URL = re.compile(r"https?://")


def audit(path):
    text = io.open(path, encoding="utf-8").read()
    lines = text.split("\n")
    cut = next((i for i, l in enumerate(lines) if ENDNOTE_HEAD.match(l)), None)
    body = "\n".join(lines[:cut] if cut is not None else lines)
    notes = lines[cut:] if cut is not None else []

    used = [int(n) for n in MARKER.findall(body)]
    defined, no_url = [], []
    for l in notes:
        m = DEFN.match(l)
        if m:
            defined.append(int(m.group(1)))
            if not URL.search(m.group(2)):
                no_url.append(int(m.group(1)))

    problems = []
    if cut is None and used:
        problems.append("%d marker(s) but NO endnote section at all" % len(used))
    for n in sorted(set(used) - set(defined)):
        problems.append("marker [%d] has no definition" % n)
    for n in sorted(set(defined) - set(used)):
        problems.append("definition %d is never cited in the prose" % n)
    if defined and defined != list(range(1, len(defined) + 1)):
        problems.append("definitions not sequential from 1: %s" % defined)
    for n in no_url:
        problems.append("definition %d carries no URL" % n)
    return used, defined, problems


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
        print("check_endnotes: NOTHING TO SCAN. %d path(s) given, 0 files read."
              % len(argv), file=sys.stderr)
        return 2
    bad = 0
    for p in targets:
        used, defined, problems = audit(p)
        name = os.path.basename(p)
        if not used and not defined:
            print("  %-50s -  no citations" % name)
            continue
        flag = "ok" if not problems else "FAILED"
        print("  %-50s %s  %d marker(s) over %d note(s)"
              % (name, flag, len(used), len(defined)))
        for pr in problems:
            bad += 1
            print("        %s" % pr)
    print("\ncheck_endnotes: read %d file(s), %d defect(s)" % (len(targets), bad))
    print("""
COVERS:        whether every citation marker resolves to a numbered endnote in
               the same chapter, whether every endnote is cited, whether the
               numbering runs 1..N, and whether each note carries a URL.
DOES NOT COVER: whether the note describes the source correctly, whether the URL
               resolves, whether the cited page actually says what the prose
               claims, or whether a claim that needs a citation has one. A
               marker on the wrong sentence passes every control here.""")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
