---
name: pubmed-search
description: Find PubMed papers for a literature review within the research scope defined in CLAUDE.md (immunopeptidomics / HLA peptidomics, neoantigens, TCRs and TCR-neoantigen reactivity, T-cell cancer immunotherapy). Use when a review question needs papers retrieved, a search needs refining, or more references are needed. Turns the question into a PubMed query, runs search.py, and saves results to results/.
---

# PubMed search

Use this skill to collect papers for a review question. Only papers saved by
this process may be cited (see Accuracy rules in CLAUDE.md).

## 1. Turn the question into a PubMed query

1. **Restate the question** in one sentence and check it fits the research
   scope in CLAUDE.md. If it drifts outside the scope, say so before searching.
2. **Split it into 2-3 key concepts.** Example: "How accurate are MS-based
   immunopeptidomics methods for finding neoantigens?" gives
   (a) immunopeptidomics, (b) neoantigens.
3. **List synonyms for each concept.** Start from the suggested terms in
   CLAUDE.md and add MeSH terms where they exist:
   - immunopeptidomics: `immunopeptidom*`, `"HLA ligandome"`, `"MHC-bound peptides"`, `"HLA peptidomics"`
   - neoantigens: `neoantigen*`, `neoepitope*`, `"Antigens, Neoplasm"[MeSH Terms]`
   - TCRs: `"TCR repertoire"`, `"TCR-pMHC"`, `"Receptors, Antigen, T-Cell"[MeSH Terms]`
   - T-cell therapy: `"TCR-T"`, `"tumor-infiltrating lymphocytes"`, `"neoantigen vaccine*"`
4. **Combine them:** join synonyms with `OR` inside brackets, and join concepts
   with `AND`. **Run two or three such queries per review question, not one.**
   See "Recall" below — one narrow query reliably misses in-scope papers.
   ```
   (immunopeptidom*[tiab] OR "HLA ligandome"[tiab] OR "MHC-bound peptides"[tiab])
   AND (neoantigen*[tiab] OR neoepitope*[tiab] OR "Antigens, Neoplasm"[MeSH Terms])
   ```
   - `[tiab]` = search title and abstract; `[MeSH Terms]` = PubMed's subject index.
   - `*` matches word endings (neoantigen, neoantigens).
   - Add `AND review[pt]` to find only reviews, or `NOT review[pt]` to skip them.
   - Avoid `NOT` for the transplantation exclusion; it can drop relevant papers.
     Screen those out by reading instead (step 3).

## Recall: why one query is not enough

Joining two concepts with `AND` demands that a paper use words from *both*
groups. In-scope papers often don't. A worked example from this project:

> `(immunopeptidom*[tiab] OR "HLA ligandome"[tiab]) AND neoantigen*[tiab]`
> returned 167 papers (2021+), while the immunopeptidomics half alone returned
> 780. Among the 613 dropped was "HLA export by melanoma cells decoys cytotoxic
> T cells to promote immune evasion" (Cell, PMID 41401806) — melanoma
> immunopeptidomics with TCR-seq, squarely in scope. Its abstract says
> "mutated proteins" and "tumor-associated antigens", never "neoantigen".

The match count does not reveal this: 167 looks like a healthy number. So:

- **Run a narrow query and a broader one**, and screen the union. The broader
  query keeps one concept as a strict anchor and widens the other, e.g.
  ```
  (immunopeptidom*[tiab] OR "HLA ligandome"[tiab] OR "MHC-bound peptides"[tiab])
  AND (neoantigen*[tiab] OR neoepitope*[tiab] OR "T cell recognition"[tiab]
       OR TCR[tiab] OR "antigen presentation"[tiab] OR "immune evasion"[tiab])
  ```
- Remember that the scope in CLAUDE.md lists immunopeptidomics, neoantigens,
  TCRs and T-cell therapy as **separate** core topics. A query that only finds
  their intersection under-serves it.
- Prefer broad retrieval plus careful screening over a narrow query. Reading 50
  extra abstracts is cheaper than missing a key paper.
- `screen.py` takes several results files at once and removes papers found by
  more than one, so screening the union costs nothing extra.

## 2. Run the search

Run from the project folder:

```
python .claude/skills/pubmed-search/search.py "<query>" --max 20 --topic <short-label>
```

Options:
- `--max N`: how many papers to save (default 20), best matches first.
- `--mindate YYYY` / `--maxdate YYYY`: limit by publication date (YYYY/MM/DD also works).
- `--topic label`: short name for the output file (otherwise taken from the query).

Example:
```
python .claude/skills/pubmed-search/search.py "(immunopeptidom*[tiab] OR \"HLA ligandome\"[tiab]) AND neoantigen*[tiab]" --max 30 --mindate 2018 --topic immunopeptidomics-neoantigens
```

**Check the match count first.** The script prints how many papers match in
total. If it's in the thousands, narrow the query (more specific terms, a date
range, `[tiab]` tags). If there are fewer than about 10, broaden it (more
synonyms, drop a concept). Rerunning is fine; files from the same day get `_2`,
`_3` added instead of being overwritten.

## 3. Check and save the results

Results are written to `results/<date>_<short-topic>.json`, containing the query,
date range, total matches, and a `papers` list where each paper has:
`pmid`, `title`, `authors`, `journal`, `year`, `pub_date` (YYYY-MM-DD), `abstract`, `doi`.

To filter by citations and journal metrics and screen for relevance, use the
`paper-screening` skill next.

After each search:
1. Read the titles and abstracts and **screen against the scope** in CLAUDE.md.
   Drop off-topic papers (e.g. HLA used only for transplant matching or disease
   association) and note why.
2. Tell the user the query used, the total match count, how many papers were
   saved, how many look relevant, and the result file path.
3. Keep the PMID and DOI of every paper you use; they are the citation source
   of truth. Never cite a paper that isn't in a results file.
4. If evidence looks thin, run another search with different synonyms rather
   than filling gaps from memory.

## Author-based questions

When the question is about one researcher's own work, search by full author
name with a date range, then keep only papers where they hold a key position:

```
python .claude/skills/pubmed-search/search.py "Bock Christoph[Full Author Name]" --mindate 2022 --max 200 --topic bock-author
python .claude/skills/pubmed-search/author_filter.py results/<date>_bock-author.json "Bock C"
```

`author_filter.py` keeps papers where the author is first, second,
second-to-last or last (narrow with `--positions first,last`), sorts them
newest first, and saves `results/<same name>_author.json`, which `screen.py`
reads as usual. Common names can match more than one person: check that the
papers' topics fit together, and say so if some look like a different person.
