# Scope: <short name>

Copy this file to `scopes/<name>.md`, fill it in, and name it in the review
question, e.g.:

    /lit-review <question> -- use scopes/<name>.md

For that run this file replaces the "Research scope" section of `CLAUDE.md`.
Everything else in `CLAUDE.md` still applies, above all the accuracy rules:
cite only retrieved papers, and never invent a paper or a finding.

## What to include
- <topics, study types or authors that are in scope>

## What to exclude
- <what is out of scope, and why>

## Subtopic labels
One label per paper, used by the screener and passed to
`make_csv.py --subtopics`. Excluded papers that fit none use `other`.
- <label 1>
- <label 2>

## Run settings (optional; leave out to keep the defaults)
- Date window: `screen.py --years-back <N>`  (default 5)
- Citation filter: `screen.py --min-citations <N>`  (default 50; 0 = off)
- Recency exemption: `screen.py --recent-months <N>`  (default 12)
- Length: `check_refs.py --min-words <N> --max-words <N>`  (default 3000-5000)

## Author-based runs (optional)
- Author as PubMed lists it, e.g. `Bock C`; full-name search term, e.g.
  `Bock Christoph[Full Author Name]`
- Positions to keep: first, second, second-to-last, last
  (`author_filter.py --positions ...`)
