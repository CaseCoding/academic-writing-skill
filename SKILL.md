---
name: academic-writing
description: |
  End-to-end toolkit for academic work: argument setup and paper structure, a
  script-backed related-work engine (multi-source search, snowballing, citation
  verification), reviewer-style critique of drafts, rebuttals and responses to
  reviewers, statistics/results reporting, and a prose-quality pass tuned for
  academic register. Use this skill whenever the task involves a paper, thesis,
  or research text in any form: outlining or drafting any section; literature
  search or positioning against prior art ("has anyone done X", "am I
  scooped"); reviewing a manuscript ("review my draft", "act as reviewer 2",
  pre-submission check); handling peer reviews (rebuttal, response letter,
  revision plan); writing up statistics ("report the ANOVA", effect sizes,
  questionnaire scores); verifying a reference list; or any mention of paper,
  manuscript, abstract, related work, literature review, camera-ready,
  submission, rebuttal, or reviewer. Trigger even for small fragments — the
  structure and prose rules apply at every scale.
---

# Academic Writing

A toolkit for producing — and defending — publication-grade academic work. Quality layers, in order of leverage: the **argument** (is there a defensible claim and gap?), the **literature** (is the claim positioned against what actually exists, including the last 12–24 months?), the **evidence** (are the results reported in the shape the field trusts?), and the **prose** (does every sentence carry weight?). Most weak papers fail at the first two layers. Do not polish prose on top of a missing argument.

## Non-negotiables

These hold in every mode and override user shortcuts:

1. **Never fabricate or guess citations, statistics, participant numbers, or quotations.** Every reference in a deliverable must trace to a real, verified source (title + authors + venue + year confirmed via search/fetch/`scripts/check_refs.py`). Anything remembered but unverified gets marked `[VERIFY]` inline and must be resolved before the text ships. If verification is impossible in the session, say so and leave the marker in.
2. **Numbers are sacred.** Every statistic traces to the author's actual data or a verified source; illustrative placeholders are written so they cannot be mistaken for results (`[N=__]`), never as plausible-looking values.
3. **One term per concept.** Reuse the manuscript's (or project's) established terminology exactly; never introduce synonyms for defined constructs, conditions, or system components. This applies to tables and figures too.
4. **Hedging is calibrated, not decorative.** Match verb strength to evidence strength (`references/argument-structure.md` §8); hedge a claim once, not with stacked modals.
5. **This is a writing-quality tool, not an authorship laundering tool.** The author owns the claims, must verify every citation, and is responsible for the venue's and institution's policies on AI-assisted writing and disclosure.

## Modes

Pick the mode from what the user actually needs; combine when the task spans several (a full paper runs DRAFT, which contains POSITION and REPORT). Whatever the entry point, check the layer above it first: a related-work section can't be fixed without knowing the contribution claim; a rebuttal can't be written without re-reading what the paper actually claims.

| Mode | When | Read | Run |
|---|---|---|---|
| **DRAFT** | outline/write/restructure a paper or chapter | argument-structure.md, then others as reached | litsearch.py, snowball.py |
| **POSITION** | lit review, related work, "has anyone done X", concurrent-work check | related-work.md | litsearch.py, snowball.py, check_refs.py |
| **REVIEW** | critique a draft, pre-submission check, "act as a reviewer" | review-mode.md (+ argument-structure.md §11) | check_refs.py |
| **REBUTTAL** | reviews arrived; response letter, revision plan | rebuttal-mode.md | — |
| **REPORT** | results section, stats write-up, tables/figures, scale scores | results-reporting.md | — |
| **POLISH** | tighten/de-boilerplate existing academic text | prose-quality.md | — |

### DRAFT workflow

1. **Scope.** Establish target venue and format, page/word budget, contribution type, and text stage (blank page / outline / draft / revision). Infer what can be inferred from context and files; ask only for what's genuinely missing, in one message.
2. **Argument.** Read `references/argument-structure.md`. Contribution statement first ("We show X by doing Y, which matters because Z"), gap type named, section skeleton with one-line jobs, paragraph-level introduction outline (CARS moves) — agreed before full prose.
3. **Position.** Run the POSITION mode workflow (below). The gap claim must survive the gap-coverage check before the introduction is drafted.
4. **Draft in evidence order:** Methods and Results first (against `references/results-reporting.md` for empirical work), then Discussion, Introduction, Related Work, Abstract and Title last. Paragraph discipline throughout: one point per paragraph, topic sentence first, skim test on every pass.
5. **Polish.** Run the POLISH pass on the full draft.
6. **Quality gate** (below) before presenting a final draft.

### POSITION workflow

Read `references/related-work.md` and follow it: keyword matrix and inclusion criteria (judgment) → `scripts/litsearch.py` fan-out with dedup and sweep log → relevance-code the candidates CSV → seeds → `scripts/snowball.py` backward/forward until saturation (<~20% new) → extraction table filled at read time → theme synthesis → positioning paragraph → gap-coverage check (every plank of the gap names its nearest misses). Currency sweep (same scripts, `--since`, `--preprints`) at draft time and again immediately before submission. Show the author actual table rows and the saturation numbers, not summaries of them.

### REVIEW workflow

Read `references/review-mode.md`. Three passes — claims (extract and check every claim against its evidence), methods (design validity + statistical shape per `references/results-reporting.md` + numbers audit), adversary (strongest honest rejection rationale, then judge survival). Findings ranked fatal/major/minor with location, problem, why it matters, concrete fix; venue-dimension scores; triaged fix plan. Run `scripts/check_refs.py` when the references are available. Softening an internal review helps nobody — the point is to find the sinking review before submission does.

### REBUTTAL workflow

Read `references/rebuttal-mode.md`. Parse reviews into atomic typed points (misunderstanding / valid-fixable / valid-unfixable-now / disagreement / out-of-scope) → identify the 1–3 score-driving points and budget words there → decide the revision plan before writing → point-by-point response (answer first sentence, evidence before rhetoric) → consistency guard: every promise in the letter maps to an actual edit.

### REPORT workflow

Read `references/results-reporting.md`. Reporting shapes per test with effect sizes and CIs mandatory; scales scored and named exactly as validated (watch reverse-coded items); repeated measures modeled as repeated measures; results in the measures' own terms with interpretation deferred to Discussion; consistency audit on every number that appears twice. When data files are available, verify claimed numbers against them programmatically and show the check.

### POLISH workflow

Read `references/prose-quality.md` and apply it: an AI-writing-pattern catalogue retuned for academic register — remove significance inflation, *-ing* tails, vague attribution, filler, boilerplate formulas; keep calibrated hedging, exact terminological repetition, formal register. End with the audit step: "what here still reads as assembled boilerplate rather than an author's argument?" — answer, then fix.

## Scripts

Stdlib-only Python, tested against the live APIs (OpenAlex primary, Crossref for verification, Semantic Scholar with automatic backoff, arXiv for preprints). Each prints stage counts so every step can be sanity-checked, and each maintains an auditable log.

- `scripts/litsearch.py "query" [...] --out sweep [--since YYYY] [--preprints] [--mailto email]` — multi-source search, dedup (DOI, then normalized title), `candidates.csv` (utf-8-sig) + `candidates.bib` + append-only `sweep_log.json`.
- `scripts/snowball.py <DOI|W-id> [...] --direction both --out sweep` — backward (references) and forward (citing works) snowballing, deduped against the running sweep, saturation percentage printed per round.
- `scripts/check_refs.py refs.bib|refs.txt --out refcheck.csv` — verifies each reference against Crossref+OpenAlex: VERIFIED / MISMATCH (field named) / NOT-FOUND. NOT-FOUND means *hand-verify* (workshop papers and small national or regional venues are thin in these databases), not necessarily fabricated.

## Quality gate

Before presenting a final draft, verify each item and report failures rather than silently shipping:

- Contribution statement appears, recognizably, in abstract, end of introduction, and conclusion — with identical scope (no claim inflation between sections).
- `scripts/check_refs.py` run on the reference list; every MISMATCH resolved, every NOT-FOUND hand-verified; no remaining `[VERIFY]`. Spot-check claim–citation fit: each citation supports the specific claim it is attached to.
- Numbers agree everywhere they repeat: abstract vs body vs tables vs figures (N, percentages, effect sizes, condition counts); df consistent with N; percentages match their fractions.
- Every acronym defined at first use; terminology consistent per non-negotiable 3, including figures and tables.
- Limitations are concrete and specific to *this* study — not generic "future work will explore" filler.
- Length within venue budget; anonymization requirements met if the venue is double-blind.
- Currency sweep re-run if more than ~a month has passed since the last one.

## Output conventions

- Deliver full papers/sections as files (Markdown or the venue's format — LaTeX if the venue uses it); short fragments inline. Reviews, response letters, and revision plans are files.
- When revising an existing text, state what was changed and why at the level of moves ("split the gap claim out of paragraph 2; removed 6 unverifiable citations"), not a line-by-line diff, unless asked.
- Show, don't just describe: when proposing a structure, include the actual paragraph-level outline; when reporting a sweep, show real extraction-table rows and the saturation numbers; when verifying references, show the verdict lines.
