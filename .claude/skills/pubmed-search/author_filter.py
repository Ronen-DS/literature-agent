"""
author_filter.py - Keep only papers where a given author is in a key position
(first, second, second-to-last or last), newest first.

Use it after search.py when a question is about one researcher's own work,
e.g. "recent papers led by Christoph Bock". The output has the same format as
a search.py results file, so screen.py can read it as usual.

Run from the project folder:
  python .claude/skills/pubmed-search/author_filter.py results/<file>.json "Bock C"
  python .claude/skills/pubmed-search/author_filter.py results/<file>.json "Bock C" --positions first,last

The author is written as PubMed lists it: last name, space, initials ("Bock C").
Output: results/<same name>_author.json
"""

import argparse
import json
from pathlib import Path

POSITION_NAMES = ("first", "second", "second-to-last", "last")


def author_positions(authors, author):
    """Return the set of key positions (from POSITION_NAMES) the author holds."""
    n = len(authors)
    found = set()
    for i, name in enumerate(authors):
        if name != author:
            continue
        # One place can count twice, e.g. in a 2-author paper the 2nd is also the last
        if i == 0:
            found.add("first")
        if i == 1:
            found.add("second")
        if i == n - 2:
            found.add("second-to-last")
        if i == n - 1:
            found.add("last")
    return found


def main():
    parser = argparse.ArgumentParser(description="Keep papers where an author is in a key position.")
    parser.add_argument("results_file", help="a search.py results file, e.g. results/2026-12-14_x.json")
    parser.add_argument("author", help='author as PubMed writes it, e.g. "Bock C"')
    parser.add_argument("--positions", default=",".join(POSITION_NAMES),
                        help="comma-separated positions to accept (default: all four: "
                             + ", ".join(POSITION_NAMES) + ")")
    args = parser.parse_args()

    wanted = {p.strip() for p in args.positions.split(",") if p.strip()}
    unknown = wanted - set(POSITION_NAMES)
    if unknown:
        parser.error(f"unknown position(s): {', '.join(sorted(unknown))}")

    path = Path(args.results_file)
    search = json.loads(path.read_text(encoding="utf-8"))

    kept = []
    for paper in search["papers"]:
        positions = author_positions(paper["authors"], args.author) & wanted
        if positions:
            # Record the position in the paper so later steps can see it
            paper["author_position"] = ", ".join(p for p in POSITION_NAMES if p in positions)
            kept.append(paper)

    kept.sort(key=lambda p: p.get("pub_date", ""), reverse=True)  # newest first

    output = dict(search, papers=kept, papers_saved=len(kept),
                  author_filter={"author": args.author, "positions": sorted(wanted),
                                 "papers_before": len(search["papers"])})
    out_path = path.with_name(path.stem + "_author.json")
    out_path.write_text(json.dumps(output, indent=2, ensure_ascii=False), encoding="utf-8")

    print(f"{len(kept)} of {len(search['papers'])} papers have {args.author} as "
          f"{' / '.join(sorted(wanted))} author")
    for paper in kept:
        has_abstract = "" if paper["abstract"] else "  [no abstract]"
        print(f"  {paper['pub_date']}  PMID {paper['pmid']}  ({paper['author_position']}){has_abstract}")
    print(f"Saved to {out_path}")


if __name__ == "__main__":
    main()
