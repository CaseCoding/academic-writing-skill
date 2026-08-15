# Related-work engine: sweep, snowball, verify, synthesize

Division of labor: the **scripts** do the mechanical layer (querying, deduplication, ID resolution, logging, BibTeX, verification); the **model and author** do the judgment layer (keyword matrix, inclusion criteria, relevance calls, theme synthesis, positioning). Never do by hand what a script does better, and never let a script make a relevance call.

Two sweeps, same machinery:

- **Foundational sweep** — build the map of prior work the paper is positioned against. Run once, early, before the introduction is drafted.
- **Currency sweep** — confirm the gap still exists and catch concurrent work: same queries with `--since <last year or two>` and `--preprints`. Run at draft time and **re-run immediately before submission** — papers appear between those two points.

## 1. Citation integrity (governs everything below)

- Never fabricate, guess, or "reconstruct from memory" a citation. Every cited paper must have been actually retrieved in-session (abstract at minimum) or explicitly verified to exist with matching title/authors/venue/year.
- A paper remembered from training but not yet verified gets `[VERIFY: probable-title, probable-authors]` inline. All `[VERIFY]` markers must be resolved or removed (with the claim rewritten) before the text ships. `scripts/check_refs.py` resolves most of them mechanically.
- Claim–citation fit is part of integrity: a real paper cited for something it doesn't say is as bad as a fake one. When extracting, record *what the paper actually found*, not what would be convenient.
- Prefer DOIs or arXiv IDs everywhere; they make verification trivial.

## 2. Keyword matrix (judgment)

Decompose the research question into 2–4 concepts; list 3–6 synonyms/variants per concept, including cross-field vocabulary (the same idea often lives under different names in neighboring fields — e.g. psychology, education, communication science, and NLP). Example shape, for a question about correcting misinformation online:

| Concept A (intervention) | Concept B (effect) | Concept C (context) |
|---|---|---|
| fact-checking label | belief updating | social media |
| correction message | misperception | news feed |
| debunking | sharing intention | online platform |
| prebunking / inoculation | attitude change | short-form video |

Queries = one term per column, combined. Don't run the full cross-product; start with the 4–6 most likely combinations and expand along whichever axis returns relevant hits. **Write inclusion/exclusion criteria before running anything** (e.g. "in: experimental studies, real misinformation items, adult participants; out: purely observational, simulation-only, commentary") so every include/exclude call can be defended if a reviewer asks why paper P is absent.

## 3. Query fan-out (scripts/litsearch.py)

```
python scripts/litsearch.py "misinformation correction" "fact-checking belief updating" \
    --per-source 25 --out sweep --mailto <author-email>
```

- Sources: OpenAlex (primary — searched on title+abstract, relevance-ranked), Semantic Scholar (secondary — automatically skipped when rate-limited), arXiv with `--preprints`.
- Output: `sweep/candidates.csv` (utf-8-sig), `sweep/candidates.bib`, `sweep/sweep_log.json`. Re-runs append and deduplicate against the existing sweep, so one `sweep/` directory accumulates the whole search history per paper.
- The **sweep log** is the audit trail: every query, source, hit count, and new-after-dedup count, timestamped. It is what turns "we searched thoroughly" into a checkable record, and it is where the saturation statement comes from.
- After each run, read the abstracts in the CSV and code the `include` column (y/n + a few words of reason). Show the author the top rows, not a summary of them.
- Venue scan supplement: if the field has canonical venues, additionally scan their recent programs by `web_search`/`web_fetch` — venue scans catch what keyword drift misses. This matters most for workshops and national/regional society venues, whose proceedings are thin in the APIs and rarely surface via OpenAlex.

## 4. Snowballing (scripts/snowball.py)

```
python scripts/snowball.py 10.1145/xxxxx W2895347742 --direction both --out sweep
```

1. From the coded candidates, pick 3–6 **seed papers**: most relevant + most cited + most recent relevant.
2. The script pulls each seed's reference list (backward) and citing works (forward) via OpenAlex, dedupes against everything already in `sweep/`, and writes `snowball_round.csv` with `via_seed` and `direction` columns.
3. Forward snowballing is the main source of concurrent-work discovery — read those rows carefully.
4. Code the `include` column, merge keepers into `candidates.csv`, add strong finds as new seeds, repeat.
5. **Stop at saturation.** The script prints the %-new figure per round; below ~20% new, the sweep has converged for its purpose. The sweep log then supports a statement like "saturation after 7 queries and two snowball rounds" — that sentence is what makes a gap claim credible.

## 5. Extraction table (judgment)

One row per included paper; fill it at read time, not from memory later.

| Field | Content |
|---|---|
| Citation | Authors (year), venue — plus DOI/arXiv ID |
| Question | What they asked |
| Method | Design, N, population, measures/scales |
| Findings | What they actually found (effect direction/size if given) |
| Relation | `builds-on` / `contrasts` / `gap-evidence` / `method-source` — one line saying how |
| Theme | Which cluster this belongs to (makes §6 a group-by instead of a re-read) |

## 6. Synthesis — themes, not papers

The related-work section is organized by **theme or tension**, never paper-by-paper.

- Each paragraph = one theme (e.g. "label-based corrections", "social correction by peers", "prebunking and inoculation"). Within it: what the cluster collectively established, where the papers disagree, and — final sentence — what the cluster leaves open. That open end is a plank of the gap.
- **Positioning paragraph** (last): "Unlike [closest work], which did A under B, this work does C under D" — explicit, naming the nearest neighbors. If the honest sentence is "X already did most of this", that's an argument-level problem to surface with the author, not to write around.
- Cite specifically, not in dumps: `[3–9]` attached to one vague sentence tells the reader nothing; differentiate or cut.

## 7. Gap-coverage check

Before drafting the introduction, test the gap claim against the table: for **each plank** of the gap, name the extraction-table rows that came *closest* and state what they did instead. Format: "Plank: nobody measured whether correction effects persist beyond a week → nearest: [A] one-week follow-up, but measured attitudes, not beliefs; [B] persistence tested, but with lab-constructed rumors; [C] real misinformation, immediate posttest only." A plank with no nearest-misses listed is either trivially true (suspicious — usually means the queries missed a vocabulary) or wrong. This check is what stands between the paper and a reviewer's one-line "the authors seem unaware of [B]".

## 8. Verification (scripts/check_refs.py)

```
python scripts/check_refs.py paper.bib --out refcheck.csv
```

- Checks every entry against Crossref and OpenAlex: fuzzy title match + first-author surname + year (±1). Verdicts: VERIFIED / MISMATCH (with the disagreeing field) / NOT-FOUND.
- Run it on the final reference list as part of the quality gate, and in REVIEW mode on other people's drafts.
- **NOT-FOUND ≠ fabricated.** Workshop papers, national-society venues, theses, and brand-new preprints are thin in these databases; verify those by hand (publisher page, arXiv, proceedings PDF) and note it. The requirement is that *someone verified each reference*, not that a database did.
- MISMATCH on year with a matching title is often an edition/reprint trap (anthology reprints of classic papers) — cite the edition actually consulted.

## 9. Currency sweep specifics

- Re-run the top 4–6 queries with `--since` set to cover the last 12–24 months and `--preprints` on; the sweep dir dedupes, so only genuinely new work surfaces.
- For each new relevant hit, ask: does it close the gap, narrow it, or leave it? Update the gap claim accordingly — shrinking a claim before a reviewer does is strictly better.
- Genuinely concurrent work (appeared while this work was underway) is handled with a short "concurrent/independent work" note, not silence. Omission reads as either ignorance or bad faith.

## 10. Reporting the sweep in-session

Before writing related-work prose, show the author: the extraction table (or its top rows — actual rows, not paraphrase), the saturation statement from the sweep log, the theme structure, and the gap-coverage check. The author confirms the map; then the section gets drafted from it.
