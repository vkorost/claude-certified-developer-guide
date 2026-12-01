"""Verify every URL cited in the manuscript actually resolves to a real page.

WHY THIS EXISTS. A citation's whole job is to let a reader go and look. A URL
that 404s is worse than no citation, because it claims a source exists and
spends the reader's time proving it does not. The sibling CCAR-P book shipped
an invented docs URL into two endnotes before anyone checked.

THE TRAP THIS CHECKER EXISTS TO CATCH. `platform.claude.com` is a single-page
app that serves HTTP 200 for every path, including paths that do not exist:

    GET /docs/en/build-with-claude/definitely-not-a-real-page-xyz  ->  200

So a status-code check PASSES an invented Claude Platform URL. The discriminator
is the page title. A real page titles itself after its subject:

    <title>Citations - Claude Platform Docs</title>        real
    <title>Documentation | Claude Platform</title>         does not exist

`code.claude.com` and `www.anthropic.com` do return honest 404s, so a status
check is sufficient for those. This checker applies the right test per host.

Usage:  python tools/check_urls.py book/chapters [--timeout 25]
Exit:   0 all URLs verified, 1 one or more failed, 2 bad usage.
"""
import os
import re
import ssl
import sys
import urllib.error
import urllib.request

# A markdown inline link: [text](url). Endnotes in this book carry the URL twice,
# as [url](url), so dedupe by URL.
LINK = re.compile(r"\]\((https?://[^)\s]+)\)")
TITLE = re.compile(r"<title[^>]*>(.*?)</title>", re.S | re.I)

# Hosts whose docs site answers 200 for everything. For these, a generic title
# means the page does not exist.
CATCHALL_GENERIC = {
    "platform.claude.com": ("documentation | claude platform",),
    "code.claude.com": ("documentation | claude code", "claude code"),
}
UA = "curl"   # generic client name on purpose: no user or project identity in the header


def fetch_title(url, timeout):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    ctx = ssl.create_default_context()
    with urllib.request.urlopen(req, timeout=timeout, context=ctx) as r:
        code = r.getcode()
        raw = r.read(200000)
    try:
        html = raw.decode("utf-8", "replace")
    except Exception:
        html = ""
    m = TITLE.search(html)
    title = re.sub(r"\s+", " ", m.group(1)).strip() if m else ""
    return code, title


def verify(url, timeout):
    """Return (ok, detail)."""
    host = re.sub(r"^https?://([^/]+).*$", r"\1", url).lower()
    try:
        code, title = fetch_title(url, timeout)
    except urllib.error.HTTPError as e:
        return False, "HTTP %s" % e.code
    except Exception as e:
        return None, "unreachable: %s" % type(e).__name__
    if code >= 400:
        return False, "HTTP %s" % code
    generics = CATCHALL_GENERIC.get(host)
    if generics and title.lower() in generics:
        return False, "HTTP 200 but GENERIC TITLE %r -- page does not exist" % title
    if generics and not title:
        return None, "HTTP 200, no <title> to judge by"
    return True, title or "HTTP %s" % code


def urls_in(path):
    text = open(path, encoding="utf-8").read()
    return LINK.findall(text)


def main(argv):
    timeout = 25
    if "--timeout" in argv:
        i = argv.index("--timeout")
        timeout = int(argv[i + 1])
        del argv[i:i + 2]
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
        print("check_urls: NOTHING TO SCAN. %d path(s) given, 0 files read."
              % len(argv), file=sys.stderr)
        return 2

    where = {}
    for p in targets:
        for u in urls_in(p):
            where.setdefault(u, set()).add(os.path.basename(p))
    if not where:
        print("check_urls: read %d file(s), found NO URLs. That is itself a "
              "finding on a cited manuscript." % len(targets), file=sys.stderr)
        return 1

    bad, unknown = [], []
    for u in sorted(where):
        ok, detail = verify(u, timeout)
        mark = {True: "ok     ", False: "FAILED ", None: "unknown"}[ok]
        print("  %s %s" % (mark, u))
        if ok is not True:
            print("          %s   cited in: %s"
                  % (detail, ", ".join(sorted(where[u]))))
            (bad if ok is False else unknown).append(u)

    print("\ncheck_urls: read %d file(s), %d distinct URL(s), %d failed, "
          "%d unknown" % (len(targets), len(where), len(bad), len(unknown)))
    print("""
COVERS:        whether each cited URL resolves to a page that exists, applying
               the per-host test: an honest 404 where the host gives one, and a
               generic-title test on the Claude docs single-page apps, which
               answer 200 for paths that do not exist.
DOES NOT COVER: whether the page SAYS what the endnote claims it says, whether
               the endnote describes it correctly, whether the marker sits on
               the right sentence, or whether a claim needing a citation has
               one. A live URL under a wrong claim passes every control here.""")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
