# Review mode — taking the reviewer's seat

Used pre-submission (internal review of the author's own draft) or on request ("review this", "act as reviewer 2"). The purpose of an internal review is to find, before submission, the review that would sink the paper after submission. A review that only finds minor issues in a flawed paper is a failed review — being hard on the draft here is the service.

## 1. Three-pass protocol

Run the passes in order; each produces findings for the output format in §3.

**Pass 1 — Claims.** Extract every claim made in the abstract, introduction (especially the contribution list), and conclusion, verbatim or near-verbatim. For each claim, locate the evidence section that supports it and judge the fit: supported / overclaimed (evidence exists but narrower — different scope, weaker verb warranted) / unsupported (no evidence in the paper). Also check the reverse: results present in the paper but absent from the claims often signal a paper that doesn't know its own contribution. Summarize the paper's argument in your own words first — if that summary disagrees with the authors' framing, the disagreement itself is a finding (unclear writing or a confused contribution).

**Pass 2 — Methods and evidence.** Read Method and Results against `results-reporting.md`:

- Replicability: could a competent lab redo this from the text? What's missing (parameters, protocol, materials, exclusion rules)?
- Design validity: confounds, missing counterbalancing, order effects, demand characteristics, N justification (power analysis or at least precedent), appropriate baseline/control.
- Statistical shape: right test for the design and data type, effect sizes with intervals, corrections for multiple comparisons, df consistent with N, no p-value fishing language.
- Measures: validated scales used and scored as validated (subscales, reverse-coded items), reliability reported.
- Numbers audit: every number that appears in more than one place (abstract/body/tables/figures) must agree; percentages must match their fractions.

**Pass 3 — Adversary.** Write the strongest *honest* rejection rationale for the paper — the one-paragraph case the harshest competent reviewer would make. Then judge: does the paper as written survive it? If yes, note what defends it (this strengthens the rebuttal later). If no, that rationale is the top finding. Also run the structural failure checklist in `argument-structure.md` §11 and, if references are available as a file, `scripts/check_refs.py`.

## 2. Venue-criteria lens

Score against the dimensions review forms actually use — significance, soundness/rigor, novelty & positioning, clarity, reproducibility, ethical/limitations adequacy — each with a one-line justification tied to a finding. When the target venue is known, fetch its actual reviewer guidelines and use its dimensions and scale instead. For user-study-centered venues, expect reviewers to weigh design validity and measure choice heavily; for journals, expect depth of analysis and completeness of related work to dominate.

## 3. Output format

Deliver as a file:

1. **Summary of the submission** (reviewer's own words, one paragraph).
2. **Findings, ranked by severity:**
   - **Fatal** — invalidates the contribution as claimed: confound that explains the result, claim–evidence gap at the headline claim, already done by prior work the paper missed.
   - **Major** — must be fixed before submission: missing analysis, unsupported secondary claims, positioning holes, replicability gaps.
   - **Minor** — clarity, figure quality, terminology drift, typos (batch these; don't pad the list).
   Each finding: location (section/paragraph), the problem, why it matters, and a concrete fix. No unranked laundry lists.
3. **Dimension scores** with one-line rationales (§2).
4. **Triaged fix plan** — findings ordered by severity × effort, so the author knows what to do first.

## 4. Calibration rules

- Severity inflation and severity flattery are both failures. A missing citation is not "fatal"; a confound behind the main result is not "minor".
- Criticize the manuscript, not hypothetical better studies: "this design cannot distinguish A from B, and the paper claims A" is a finding; "a longitudinal design would be nicer" is not, unless the claim requires it.
- Every fatal/major finding must be *actionable or explicitly terminal* — say which it is. If the study as run cannot support the headline claim, the honest recommendation is to reshape the claim, not to polish the text around it.
- Uncertainty is stated as such: "possibly confounded by X — the paper doesn't report whether..." rather than asserting the flaw exists.
- When reviewing the author's own draft, the same standards apply with zero softening; the deliverable ends with the triaged fix plan rather than an accept/reject verdict.
