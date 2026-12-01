"""Verify the coverage map against the blueprint it claims and the files on disk.

WHY THIS EXISTS. The README makes a load-bearing promise about this book: that
the ordering bet "costs no coverage", and that the coverage map is the proof,
failing if any skill is unclaimed or claimed twice or if it names a chapter that
is not on disk. That promise was originally kept by a generator that built the
map from a plan file. The map is now maintained by hand, so the promise needed
an instrument that lives in the repository and that a reader can run.

This checks four things:

  * every skill listed in a domain table is owned by exactly one chapter
  * every chapter number the map names exists as a file in the chapters dir
  * the eight domain weights sum to 100
  * the skill total the map states matches the skills it actually lists

Usage:  python tools/check_coverage.py [book/chapters]
Exit:   0 clean, 1 defects found, 2 bad usage.
"""
import io
import os
import re
import sys

SKILL_ROW = re.compile(r"^\|\s*\*\*(\d+\.\d+)\*\*\s*([^|]*?)\s*\|\s*([^|]*?)\s*\|")
WEIGHT_ROW = re.compile(r"^\|\s*(\d)\s+([A-Za-z,\- ]+?)\s*\|\s*\*\*(\d+)%\*\*\s*\|")
CHAPTER_REF = re.compile(r"Chapter\s+(\d+)")
TOTAL = re.compile(r"Total skills:\s*\*\*(\d+)\*\*")


def main(argv):
    chapters_dir = argv[0] if argv else "book/chapters"
    if not os.path.isdir(chapters_dir):
        print("check_coverage: %s is not a directory" % chapters_dir, file=sys.stderr)
        return 2
    path = os.path.join(chapters_dir, "95-coverage-map.md")
    if not os.path.isfile(path):
        print("check_coverage: no coverage map at %s" % path, file=sys.stderr)
        return 2

    on_disk = {}
    for f in sorted(os.listdir(chapters_dir)):
        m = re.match(r"^(\d\d)-.*\.md$", f)
        if m and m.group(1) not in ("95", "96", "00"):
            on_disk[int(m.group(1))] = f

    text = io.open(path, encoding="utf-8").read()
    owners, weights, problems = {}, {}, []

    for line in text.split("\n"):
        m = SKILL_ROW.match(line)
        if m:
            sid, name, owned = m.group(1), m.group(2), m.group(3)
            chs = [int(c) for c in CHAPTER_REF.findall(owned)]
            if sid in owners:
                problems.append("skill %s is claimed twice" % sid)
            elif len(chs) != 1:
                problems.append("skill %s names %d owning chapters, expected 1: %r"
                                % (sid, len(chs), owned.strip()))
            else:
                owners[sid] = (chs[0], name.strip())
            continue
        m = WEIGHT_ROW.match(line)
        if m:
            weights[int(m.group(1))] = (int(m.group(3)), m.group(2).strip())

    # every owning chapter must exist on disk
    for sid, (ch, name) in sorted(owners.items()):
        if ch not in on_disk:
            problems.append("skill %s is owned by Chapter %d, which is not on disk" % (sid, ch))

    # every chapter on disk should own or support something
    named = set(int(c) for c in CHAPTER_REF.findall(text))
    named |= set(int(n) for n in re.findall(r"^\|\s*(\d+)\s*\|", text, re.M))
    for ch, f in sorted(on_disk.items()):
        if ch not in named:
            problems.append("Chapter %d (%s) is on disk and the map never names it" % (ch, f))

    if len(weights) != 8:
        problems.append("found %d domain weight rows, expected 8" % len(weights))
    else:
        total = sum(w for w, _ in weights.values())
        if total != 100:
            problems.append("domain weights sum to %d%%, not 100%%" % total)

    m = TOTAL.search(text)
    if not m:
        problems.append("the map does not state a skill total")
    elif int(m.group(1)) != len(owners):
        problems.append("the map says %s skills and lists %d"
                        % (m.group(1), len(owners)))

    print("  skills owned        : %d" % len(owners))
    print("  chapters on disk    : %d" % len(on_disk))
    print("  domain weights      : %s" % ", ".join(
        "D%d %d%%" % (d, w) for d, (w, _) in sorted(weights.items())))
    print("  weights sum         : %d%%" % sum(w for w, _ in weights.values()))
    for p in problems:
        print("  FAILED  %s" % p)
    print("\ncheck_coverage: %d defect(s)" % len(problems))
    print("""
COVERS:        that each skill in the map is owned by exactly one chapter, that
               every owning chapter exists on disk, that no chapter on disk is
               missing from the map, that the eight domain weights sum to 100,
               and that the stated skill total matches the skills listed.
DOES NOT COVER: whether the weights match the published blueprint, whether the
               skill names or numbers are current, or whether the owning
               chapter actually teaches the skill. A map that is internally
               consistent and describes last year's exam passes every control
               here. Read it against the guide.""")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
