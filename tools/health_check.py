#!/usr/bin/env python3
"""The site health check, as one command. Run from the repo root:

    python3 tools/health_check.py

This is the eight point check described in CLAUDE.md. It existed as ad hoc
shell and python typed fresh each time, which drifted: it produced two false
alarms in four runs (flagging the word "deflasked" in public teaching
articles, and counting a comment as a config flag). A check that cries wolf
gets ignored, and then it is worse than no check.

Point 8 lives in tools/smoke_test.py because it needs a browser. This runs it
and folds in the result.

Exit code 0 means everything passed, 1 means something needs attention.
"""
import json
import os
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile
from collections import Counter

ROOT = pathlib.Path(__file__).resolve().parent.parent
os.chdir(ROOT)

# Folders that are meant to be served. Everything else must be 404d.
# Do not add to this without opening the folder: src/ was waved through once
# on the strength of its name and turned out to be dead marketing drafts.
# studio/ added 19 Dec 2026 and opened before adding: it is Kat's own plant
# and order app (index.html, sw.js, manifest, three icons) and nothing else.
# It has to be served or she cannot open it on her phone, so it is public on
# purpose. It holds no records: those live in IndexedDB on her device. It is
# kept out of search by robots.txt and by an X-Robots-Tag header on /studio/*.
# links/ added 23 Dec 2026 and opened before adding: it is the contact card Kat
# sends to customers (index.html and the logo, nothing else). Every value on it
# is already public, the site, the Instagram handle, the Facebook page, the
# business WhatsApp number, contact@, and the Bit/PayBox number she posts
# herself. It has to be served or the link she sends is dead. It carries no
# prices, no customer names and no supplier anything.
PUBLIC_DIRS = {"plants", "assets", "articles", "encyclopedia", "stickers", "studio", "links"}

problems = []
passes = []


def ok(msg):
    passes.append(msg)


def bad(msg):
    problems.append(msg)


def strip_comments(text):
    """Config comments are not config. Counting them caused a false alarm."""
    return "\n".join(l for l in text.splitlines() if not l.strip().startswith("#"))


def sh(*args):
    return subprocess.run(args, capture_output=True, text=True).stdout


def normalise_html(text):
    """Flatten the differences Netlify's pretty-URL post-processing introduces.

    It rewrites href/src quoting to single quotes and strips the ".html" from
    internal links, so the deployed bytes never match the committed bytes even
    when the content is identical. Compare normalised text, not a checksum.
    """
    text = re.sub(r"""=(['"])([^'"]*)\1""", lambda m: '="' + m.group(2) + '"', text)
    text = re.sub(r'="(/[^"#?]*?|https://pinkleaf\.co\.il/[^"#?]*?)\.html"', r'="\1"', text)
    return "\n".join(l.rstrip() for l in text.splitlines())


def live_main_check(ahead):
    """Compare the deployed homepage against origin/main.

    Skips cleanly when the sandbox cannot reach the domain, which is the normal
    case: only a session whose environment allows pinkleaf.co.il can run it.
    A skip is never a failure, or every ordinary session would cry wolf.
    """
    try:
        import urllib.request

        with urllib.request.urlopen("https://pinkleaf.co.il", timeout=30) as r:
            live = r.read().decode("utf-8", "replace")
    except Exception as e:
        ok(f"1b deployed: skipped, cannot reach pinkleaf.co.il from here ({type(e).__name__})")
        return
    committed = sh("git", "show", "origin/main:index.html")
    if not committed:
        ok("1b deployed: skipped, could not read origin/main:index.html")
        return
    if normalise_html(live) == normalise_html(committed):
        extra = f", branch is {ahead} ahead and NOT live" if ahead else ""
        ok(f"1b deployed: live homepage matches origin/main{extra}")
    else:
        bad(
            "1b deployed: LIVE HOMEPAGE DIFFERS FROM origin/main. "
            "Either main has commits that were never deployed, or the live site "
            "was uploaded by hand from somewhere else. Deploy from main with "
            "`sh tools/deploy.sh` before trusting any price on the store."
        )


def main():
    html = pathlib.Path("index.html").read_text(encoding="utf-8")

    # 1. Branch drift
    subprocess.run(["git", "fetch", "-q", "origin", "main"], capture_output=True)
    behind = len(sh("git", "log", "--oneline", "HEAD..origin/main").split("\n")) - 1
    ahead = len(sh("git", "log", "--oneline", "origin/main..HEAD").split("\n")) - 1
    (bad if behind else ok)(f"1 drift: {behind} behind main, {ahead} ahead")

    # 1b. Is main actually deployed?
    # Until 17 Dec 2026 no cloud session could reach pinkleaf.co.il, so "did it
    # ship" could only be answered from the Netlify dashboard or by asking Kat.
    # A session whose network policy allows the domain can answer it here.
    # Netlify's pretty-URL post-processing rewrites href quoting and strips
    # ".html", so compare on normalised text, never on a checksum of the file.
    live_main_check(ahead)

    # 2. Schema against store
    pm = re.search(r"const ITEM_PRICES = \{(.*?)\n        \};", html, re.S)
    prices = dict(re.findall(r'"([^"]+)"\s*:\s*(\d+)', pm.group(1)))
    mismatch = checked = 0
    for blk in re.findall(r'<script[^>]*application/ld\+json[^>]*>(.*?)</script>', html, re.S):
        for node in json.loads(blk).get("@graph", []):
            if "#product-" not in node.get("@id", ""):
                continue
            pid = node["@id"].split("#product-")[-1]
            offers = node.get("offers") or []
            if isinstance(offers, dict):
                offers = [offers]
            for o in offers:
                checked += 1
                name = o.get("name")
                key = f"{pid}_{name}" if name else None
                cands = [k for k in prices if k.startswith(pid + "_")]
                if key and key in prices:
                    expect = int(prices[key])
                elif len(cands) == 1:
                    expect = int(prices[cands[0]])
                else:
                    continue
                if int(o["price"]) != expect:
                    mismatch += 1
    (bad if mismatch else ok)(
        f"2 schema: {checked} offers, {mismatch} disagree with the store"
        + ("  run tools/build_product_schema.py" if mismatch else "")
    )

    # 3. Store data integrity
    m = re.search(r"const ALL_STORE_ITEMS = \[(.*?)\n        \];", html, re.S)
    items = []
    for line in m.group(1).splitlines():
        i = re.search(r'id:\s*"([^"]+)"', line)
        if not i:
            continue
        av = re.search(r"availability:\s*\[([^\]]*)\]", line)
        st = re.search(r'status:\s*"([^"]+)"', line)
        items.append((i.group(1),
                      re.findall(r'"([^"]+)"', av.group(1)) if av else [],
                      st.group(1) if st else ""))
    valid = {f"{i}_{o}" for i, a, _ in items for o in a}
    unpriced = [f"{i}_{o}" for i, a, st in items if st != "coming"
                for o in a if f"{i}_{o}" not in prices]
    orphans = [k for k in prices if k not in valid]
    dupes = [k for k, v in Counter(i for i, _, _ in items).items() if v > 1]
    trouble = unpriced or orphans or dupes
    (bad if trouble else ok)(
        f"3 store data: {len(items)} items, {len(unpriced)} unpriced, "
        f"{len(orphans)} orphan prices, {len(dupes)} duplicate ids"
    )

    # 4. Private data. Match the assignment shape, never a bare word: the word
    # deflasked is legitimate in an article teaching what deflasking is.
    leak = sh("grep", "-rnE", r'(acclimation|stage)\s*:\s*"|"in-transit"|"customs"',
              "--include=*.html", ".")
    (bad if leak.strip() else ok)(
        "4 private data: " + ("CLEAN" if not leak.strip() else leak.strip()[:200])
    )

    # 5. It still parses
    broken = 0
    for f in ["index.html", "stickers/index.html", "404.html"]:
        t = pathlib.Path(f).read_text(encoding="utf-8")
        for b in re.findall(r"<script(?![^>]*\bsrc=)[^>]*>(.*?)</script>", t, re.S):
            if "application/ld+json" in b[:80] or '"@context"' in b[:200]:
                try:
                    json.loads(b)
                except Exception:
                    broken += 1
                continue
            tf = tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8")
            tf.write(b)
            tf.close()
            if subprocess.run(["node", "--check", tf.name], capture_output=True).returncode:
                broken += 1
            os.unlink(tf.name)
    (bad if broken else ok)(f"5 parses: {broken} broken script blocks")

    # 6. Switches wired but empty
    empties = [v for v in ("STOCK_SHEET_CSV", "INVOICE4U_PAY_URL")
               if re.search(v + r"\s*=\s*''", html)]
    ok(f"6 unbuilt switches: {', '.join(empties) if empties else 'none'}"
       + ("  (feature reads as done and does nothing)" if empties else ""))

    # 7. Internal folders blocked, with force
    toml_raw = pathlib.Path("netlify.toml").read_text(encoding="utf-8")
    toml = strip_comments(toml_raw)
    dirs = [p.name for p in pathlib.Path(".").iterdir() if p.is_dir() and p.name != ".git"]
    unblocked = [d for d in dirs if d not in PUBLIC_DIRS and f'/{d}/*' not in toml]
    rules = toml.count("status = 404")
    # Count force only on the 404 blocks: other forced rules (rewrites,
    # a holding page) are fine and must not skew the comparison.
    forced = sum(1 for blk in toml.split("[[redirects]]")
                 if "status = 404" in blk and "force = true" in blk)
    issue = unblocked or rules != forced
    (bad if issue else ok)(
        f"7 folders: {len(unblocked)} unblocked {unblocked or ''}, "
        f"{rules} rules / {forced} forced"
        + ("  force=true missing, Netlify will serve the file anyway" if rules != forced else "")
    )

    # 8. Behaviour
    #
    # The smoke test needs playwright, and the interpreter that runs this script
    # is not always the one that has it. A fresh cloud container ships several
    # pythons and playwright sits in exactly one of them, which on 10 Oct 2026
    # made point 8 report SMOKE TEST FAILED when every one of its nine checks
    # actually passed. A missing module is a machine problem, not a broken
    # store, and the two must not read the same. So: try each interpreter, and
    # only call it a failure once one of them could actually load playwright.
    candidates, seen = [], set()
    for exe in [sys.executable, "python3", "python3.13", "python3.12", "python3.11"]:
        path = shutil.which(exe) if not os.path.isabs(exe) else exe
        if path and path not in seen:
            seen.add(path)
            candidates.append(path)

    r = None
    for exe in candidates:
        r = subprocess.run([exe, "tools/smoke_test.py"], capture_output=True, text=True)
        if not (r.returncode and "No module named 'playwright'" in r.stderr):
            break

    if r is not None and r.returncode and "No module named 'playwright'" in r.stderr:
        bad("8 store works: SKIPPED, playwright is not installed on any python here. "
            "Install it (pip install playwright) and rerun. This is the machine, not the store.")
    else:
        (bad if r.returncode else ok)(
            "8 store works: " + ("all smoke checks passed" if not r.returncode
                                 else "SMOKE TEST FAILED\n" + r.stdout)
        )

    # 9. Catalogue lock: Kat's names, photos and prices, frozen.
    # On 25/26 Oct 2026 invented card names and two swapped photos sat live for
    # months because nothing compared the store to what Kat labelled. This does.
    r = subprocess.run([sys.executable, "tools/catalogue_lock.py", "check"],
                       capture_output=True, text=True)
    (bad if r.returncode else ok)(
        "9 catalogue lock: " + (r.stdout.strip() if not r.returncode
                                else "FAILED, store drifted from Kat's labels\n" + r.stdout)
    )

    print("\n  ".join(["PASS"] + passes))
    if problems:
        print("\n  ".join(["\nNEEDS ATTENTION"] + problems))
        return 1
    print("\nall clear")
    return 0


if __name__ == "__main__":
    sys.exit(main())
