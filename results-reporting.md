# Results and statistics reporting

For empirical papers, especially questionnaire-and-behavior studies (HCI, psychology, and behavioral-science style). The rule above all others: **numbers are sacred** — every statistic in a deliverable traces to the author's actual data or a verified source. Never invent an illustrative value and leave it unmarked; placeholders are written as `[N=__]` so they cannot survive to submission unnoticed.

## 1. Reporting shapes for common tests

One sentence per effect: test, statistic with df, exact p, effect size with interval, then direction and magnitude in words the reader can use.

| Test | Shape |
|---|---|
| t-test | t(df) = x.xx, p = .xxx, d = x.xx [95% CI a, b] — plus both group M(SD) |
| ANOVA | F(df1, df2) = x.xx, p = .xxx, η²p = .xx; post-hocs named with correction (Tukey/Holm/Bonferroni) and their own p, d |
| Non-parametric | Mann–Whitney U / Wilcoxon T / Kruskal–Wallis H with n's, exact p, r or rank-biserial; Mdn(IQR) per group |
| Mixed-effects model | model structure stated (fixed + random effects, e.g. random intercepts per participant), coefficient β with SE or CI, test used for p (Satterthwaite/LRT); the right default for designs with repeated measures per participant (multi-session, multi-trial, or diary studies) |
| χ² | χ²(df, N) = x.xx, p = .xxx, Cramér's V or φ; observed counts, not just percentages |

Conventions: exact p to three decimals (p < .001 below that; never "p = .000", never significance stars as the only information); no leading zero for quantities bounded by 1 (p, r, η²); two decimals for descriptive statistics unless the scale's precision warrants otherwise; N per condition always stated; direction in words after the numbers ("the spaced condition retained more items than...").

## 2. Questionnaire and scale scores

- **Score subscales as validated, name them exactly** as the original instrument does — never invent, merge, or rename subscales. Cite the original scale papers (sweep-verified like any citation). Report per-subscale means and the reliability the field expects (usually Cronbach's α per subscale per condition or group).
- **Reverse-coded items must be flipped before averaging.** Many standard instruments alternate item polarity (usability, workload, and attitude scales alike); an implausibly low α or a correlation with the wrong sign is the classic symptom of a missed reverse-coding, so check for it before reporting.
- **Very short scales** (e.g. two items per construct, as in TIPI-style short Big Five measures): low α is expected by construction — cite the instrument's test–retest rationale instead of apologizing, and do not drop items to "improve" reliability on a 2-item scale.
- Single Likert items are ordinal: Mdn and appropriate ordinal tests, not means with t-tests, unless a defended aggregate is formed.
- Repeated questionnaire blocks across sessions or trials (the same block re-administered at each time point) are repeated measures: model them as such (mixed model or RM-ANOVA), and report the time structure explicitly.

## 3. Descriptives discipline

M(SD) for roughly symmetric data, Mdn(IQR) for skewed or ordinal; per condition and overall; distributional statements ("14 of 18 participants improved from pre to post") often carry more information than another mean and are hard evidence for discussion claims. Exclusions and missing data: rule stated *as decided before analysis*, counts given, and the N used by every test consistent with them.

## 4. Tables and figures

- Table for exact values, figure for patterns; never both for the same numbers.
- Error bars must say what they are (95% CI vs SE vs SD — a caption without this is a finding in review mode). Prefer CIs.
- Captions are self-contained: design, N, what the marks mean. A reader who sees only the figure and caption should not be misled.
- Condition labels in tables/figures are *identical strings* to the text (one term per concept applies to graphics too).
- Show individual-level data where N is small (dots over bars); bar-only plots of N≈15/condition hide everything reviewers want to see.

## 5. The Results/Discussion boundary

Results reports what was observed, in the measures' own terms, in preregistered-or-planned order — primary outcome first, not best-result-first. Interpretation ("suggesting participants engaged more deeply with the spaced schedule") belongs to Discussion; a manipulation check is Results, its implications are Discussion. In Discussion, every interpretive claim points back at a specific reported statistic, at the hedging level that statistic supports (`argument-structure.md` §8).

## 6. Anti-patterns

- "Marginally significant" / "trend toward significance" for p ≈ .05–.10 used as if it were a weaker significance tier — either report it as non-significant with its effect size, or motivate an explicitly exploratory reading.
- Effect-size-free significance claims ("a significant large effect" with no d/η²), or "large effect" without the number.
- Selective reporting: analyses that were planned get reported whether or not they came out; dropping them is visible in the measures list and reads as fishing.
- Percentages without base counts ("60% preferred..." — of how many?); percentages that don't match their fractions.
- df that don't match N and design (df tell reviewers your real N — check they agree with the participants section).
- Post-hoc storytelling presented as prediction; if the hypothesis came after seeing data, say so.

## 7. Consistency audit (feeds the quality gate and review mode)

Recompute or cross-check every number that appears in more than one place: abstract vs body vs tables vs figures (N, percentages, means, effect sizes, condition counts). Where the data files are available, verify claimed values against them programmatically and show the check ("Table 2 col 3 recomputed from data: matches"). Numbers that cannot be traced are `[VERIFY]`-marked and blocking.
