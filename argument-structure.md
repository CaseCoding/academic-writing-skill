# Argument setup and paper structure

The order of operations matters: contribution → gap → skeleton → paragraphs → sentences. Fixing a broken argument at the sentence level is impossible, so resolve each level before descending.

## 1. The contribution statement

Write it before anything else, in one sentence:

> We show **X** (the claim) by doing **Y** (the method/evidence), which matters because **Z** (who cares and why).

Tests it must pass:

- **Falsifiable X.** "We explore the design space of..." is an activity, not a claim. "We show that condition A improves recall more than condition B" is a claim.
- **Y actually supports X.** A study with N=12 supports "preliminary evidence that...", not "we demonstrate that...".
- **Z names a reader.** "Advances the field" is empty. "Lets instructors choose between the two feedback schedules without running their own study" names a reader.

If the author cannot fill X, the paper is not ready to draft; help them find X in their results first.

## 2. Contribution types (drives verbs and skeleton)

Name the contribution type explicitly — it constrains what the paper may claim and how it is organized:

| Type | X may claim | Skeleton emphasis | Typical trap |
|---|---|---|---|
| Empirical study | an effect/relationship, at the tested scope | Method + Results carry the paper | Claiming design guidance from one study |
| System | the system achieves capability C under conditions | Architecture + evaluation | Demo without evaluation ("we built it" is not a claim) |
| Method/technique | method beats baseline B on measure M | Comparative evaluation, ablations | No baseline, or a strawman baseline |
| Theory/model | model explains/predicts phenomenon better | Derivation + confrontation with data | Unfalsifiable framing |
| Replication/extension | R holds / fails / holds only under K | Faithfulness to original + deviations table | Underpowered "failed" replication |
| Dataset/resource | resource enables analyses A with properties P | Collection protocol + validation + example use | No demonstrated use |

Mixed papers (common: system + empirical study) pick a **primary** type; the secondary contribution gets one contribution-list bullet, not equal billing.

## 3. Gap types (drives the introduction)

The introduction's job is to make a specific gap credible. Name which kind is being claimed, because each is defended differently:

| Gap type | Claim shape | Defended by |
|---|---|---|
| Empirical | "Nobody has measured X in setting S" | Sweep evidence: closest studies and what they measured instead |
| Methodological | "Existing methods can't do X" | Showing where prior methods break, concretely |
| Theoretical | "Theory T hasn't been applied/tested in domain D" | Establishing both T and D, then the missing bridge |
| Population/context | "Findings from P1 may not hold for P2" | Reasons the populations plausibly differ |
| Replication/extension | "Result R is unconfirmed / boundary conditions unknown" | The importance and fragility of R |

A gap claim is only as strong as the sweep behind it (see `related-work.md`, especially the gap-coverage check). "To the best of our knowledge, no prior work..." is only writable after the sweep, and at most once per paper.

## 4. Introduction structure — CARS moves

Use Swales' Create-A-Research-Space model as the skeleton. Typical proportions for a conference paper introduction (~0.75–1.5 pages):

1. **Move 1 — Establish the territory** (1–2 paragraphs). What's the phenomenon/problem, why does it matter now? Concrete stakes beat sweeping claims: cite the specific application or finding that motivates the area, not "In recent years, X has attracted increasing attention."
2. **Move 2 — Establish the niche** (1 paragraph). The gap, in the shape from §3. Name the closest prior work here — hiding it until Related Work reads as evasive.
3. **Move 3 — Occupy the niche** (1–2 paragraphs). What this paper does (compressed method), what it found (headline result, with a number if there is one), and an explicit contribution list if the venue's papers use one. The contribution statement from §1 lands here, nearly verbatim.

Outline these moves at paragraph level and get them agreed before writing full intro prose.

## 5. Section skeleton — every section has one job

| Section | Its one job | Common failure |
|---|---|---|
| Abstract | The whole argument in miniature (see §8) | Written first and never updated to match results |
| Introduction | Make the gap credible and claim the contribution | A literature survey with no argument |
| Related work | Position, not enumerate (see related-work.md §6) | Annotated bibliography, one paragraph per paper |
| Method | Enough detail to replicate and to judge validity | Justifying nothing ("we chose 3 rounds" — why?) |
| Results | What was observed, in the measures' own terms (see results-reporting.md) | Interpreting while reporting |
| Discussion | What the results mean for the claim; limitations; alternatives | Repeating the results section in softer words |
| Conclusion | Restate claim at exactly the evidence-supported scope | New claims appearing here |

Drafting order: Method → Results → Discussion → Introduction → Related Work → Abstract → Title. The constrained sections anchor the argumentative ones. For empirical papers, write the Results section against `results-reporting.md` — reporting shape is part of structure, not polish.

## 6. Thesis-scale structure

A thesis is not a long paper; it is a claim tree.

- **One thesis statement** at the root (same X-Y-Z shape, wider scope). Every chapter has its own contribution statement that must be a *plank* of the root claim — if a chapter's claim doesn't support the thesis statement, the chapter is in the wrong thesis.
- **Chapter-level skim test:** reading only each chapter's first paragraph (and the intro's chapter roadmap) must reproduce the thesis argument, exactly as paragraph-level skim works within a paper (§7).
- Chapters adapted from published papers keep their internal structure but their introductions get rewritten against the thesis: the gap each paper claimed becomes a *sub-gap* of the thesis gap, and repeated background is hoisted to the background chapter — once.
- The background chapter obeys related-work rules (themes, positioning), just longer; it earns its length by being the place every later chapter points into instead of re-explaining.

## 7. Paragraph discipline

- **One point per paragraph.** If a paragraph makes two points, split it.
- **Topic sentence first.** The first sentence states the point; the rest is evidence and interpretation. Not suspense structure.
- **The skim test.** Concatenate only the first sentence of every paragraph: the result must read as a compressed, correct version of the paper's argument. Run this test on every draft; it exposes buried claims and orphan paragraphs faster than full reading.
- **Claim–evidence–warrant at sentence scale.** A claim sentence is followed by its evidence (data, citation) and, where the link isn't obvious, the warrant connecting them. A cited claim with no stated relevance is decoration.

## 8. Calibrated hedging

Match the verb to the evidence; hedge exactly once per claim.

| Evidence strength | Verbs |
|---|---|
| Direct, significant, replicated | demonstrate, show, establish |
| Direct, single study | show, find, observe |
| Significant but indirect / secondary measure | indicate, provide evidence that |
| Trend, underpowered, exploratory | suggest, are consistent with |
| Speculation beyond the data | may, could, one interpretation is |

Defects to fix on sight: stacked modals ("may potentially suggest"), scope drift (abstract says "demonstrate", discussion says "suggest" for the same result — align to the weaker one), and hedging the method instead of the claim ("we attempted to measure" — you measured; hedge the inference, not the act).

## 9. Abstract formula

One sentence each, in order: context/problem → gap → approach (what was done, with the key design fact, e.g. N and conditions) → headline result **with numbers** → implication. 120–200 words for most venues. No citations, no "in this paper we will", no result-free abstracts ("results are discussed").

## 10. Titles

Prefer claim-bearing or design-bearing titles over topic-only titles: "Spaced feedback outperforms immediate feedback after a one-week delay" > "A study of feedback timing in online learning". If the venue's culture is topic-titles, use topic + specific mechanism. Never promise more than the results section delivers.

## 11. Structural failure checklist

Scan every draft for these before prose work (REVIEW mode runs this list too):

- Introduction that surveys instead of argues (no gap sentence findable).
- Gap stated but never connected to what the paper does (Move 2 and Move 3 don't touch).
- Related work that never says how *this* paper differs.
- Discussion that re-narrates results without addressing the claim, alternatives, or limitations.
- Generic limitations ("small sample size, future work will explore more conditions") in place of specific ones (what exactly the sample/setup prevents concluding).
- Conclusion scope wider than the evidence ("we demonstrated that the intervention changes behavior" from one task, one population, one session).
- Contribution type mismatch (§2): system paper claiming empirical effects it never tested, or empirical paper claiming its apparatus as a contribution without evaluating it as one.
