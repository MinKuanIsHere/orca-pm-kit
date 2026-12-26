#!/usr/bin/env python3
"""Copy the role and skill texts into the web page.

python3 tools/sync_prompts.py          write the page
python3 tools/sync_prompts.py --check  exit 1 if the page differs from the sources
"""
import html
import re
import sys
from pathlib import Path

ASSETS = Path(__file__).resolve().parent.parent / "skills" / "orca-pm-setup" / "assets"
PAGE = ASSETS / "pages" / "orca-usage.html"


def fill(match):
    source = (ASSETS / match["source"]).read_bytes().decode("utf-8")
    if "\r" in source:
        sys.exit(f"{match['source']} has CR line ends, which a browser would change")
    # A browser drops one line break right after <pre>, so add one it can drop.
    return f"{match['open']}\n{html.escape(source, quote=False)}</pre>"


def main():
    page = PAGE.read_bytes().decode("utf-8")
    synced, count = re.subn(r'(?P<open><pre [^>]*data-source="(?P<source>[^"]+)">).*?</pre>', fill, page, flags=re.S)
    if not count:
        sys.exit("No prompt blocks found")
    if "--check" in sys.argv:
        if synced != page:
            sys.exit("The page differs from the sources. Run: python3 tools/sync_prompts.py")
    else:
        PAGE.write_bytes(synced.encode("utf-8"))
    print(f"{count} prompts match their sources")


if __name__ == "__main__":
    main()
