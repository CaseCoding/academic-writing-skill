# Prose-quality pass (de-boilerplating, academic register)

A pattern catalogue for removing signs of AI-assembled or boilerplate writing, derived from Wikipedia's "Signs of AI writing" catalogue and retuned for academic register. The target is not conversational voice but academic prose in which every sentence carries a claim, evidence, or a necessary transition — nothing reads as assembled filler. If a general-purpose "humanizer" skill is installed in this environment, it can be read for extra worked examples, applied through the adaptations in §2–3; this file is self-sufficient if it is not.

This pass runs on a structurally sound draft. It cannot rescue a missing argument — check the argument layer first.

## 1. Patterns that transfer directly — remove on sight

| # | Pattern | Watch for | Fix |
|---|---|---|---|
| 1 | Significance inflation | "pivotal", "crucial role", "testament", "underscores the importance", "marks a shift", "evolving landscape", "paving the way" | State the specific fact or effect; let the reader judge significance |
| 2 | Superficial *-ing* tails | "..., highlighting/underscoring/showcasing/reflecting X" | Cut, or promote to its own sentence with actual content |
| 3 | Promotional adjectives | "novel" (repeated), "powerful", "seamless", "comprehensive", "state-of-the-art" (unbenchmarked) | Claim the property with evidence or drop the adjective |
| 4 | Vague attribution | "researchers agree", "it is widely known", "studies have shown" (uncited), "experts argue" | Cite the specific work(s) or delete the claim |
| 5 | Copula avoidance | "serves as", "stands as", "functions as", "boasts" | "is" / "has" |
| 6 | Rule-of-three reflex | Triplet lists where two or four items are the truth | List exactly what's true |
| 7 | Negative parallelism | "not just X, but Y", "It's not merely..." | State Y |
| 8 | False ranges | "from X to Y" where X,Y aren't on a scale | Name the actual items |
| 9 | Filler phrases | "In order to", "It is important to note that", "Due to the fact that", "At this point in time" | "To", delete, "Because", "Now" |
| 10 | Formulaic sections | "Challenges and Future Directions" boilerplate, "Despite these challenges... continues to..." | Concrete limitations and concrete next steps only |
| 11 | Generic conclusions | "promising avenue", "exciting direction", "the future looks bright" | End on the claim at its supported scope |
| 12 | Chatbot artifacts | "I hope this helps", "Certainly!", roadmap fluff left from drafting | Delete |
| 13 | Knowledge-cutoff hedges | "based on available information", "as of this writing" (unneeded) | Verify the fact (sweep) and state it |
| 14 | Stacked hedges | "may potentially suggest that ... could" | One calibrated hedge (argument-structure.md §8) |
| 15 | AI-vocabulary clustering | "delve", "intricate interplay", "tapestry", "foster", "landscape" (abstract), "leverage" as verb-for-use | Plain precise verbs and nouns |
| 16 | Mechanical boldface / emoji / decorated lists | bold-header bullet lists in running text | Prose paragraphs; tables only for genuinely tabular content |
| 17 | Em-dash overuse | several — per paragraph | Commas, parentheses, or two sentences; keep the rare dash that earns it |

## 2. Humanizer-style guidance that does NOT transfer — override it

Conversational de-AI-ing advice targets blogs and essays. In papers:

- **No injected personality, humor, or "mess".** Author presence in academic prose comes from *judgment*: taking a position ("We argue that..."), choosing what to compare, stating concrete limitations, and interpreting rather than narrating. Not from asides or first-person feelings.
- **First person:** "we" for actions and claims is standard in most engineering and empirical-science venues and better than passive contortions ("it was decided"). "I" only in single-author venues/theses where conventional.
- **Repetition is correct.** Conversational style guides flag synonym cycling as an AI tell; in papers the rule is stronger: defined terms repeat *exactly* (one term per concept). Never "fix" repetition of construct names, condition labels, or system components.
- **Hedging is calibrated, not minimized.** Removing all hedges overclaims. Fix the stacking and the miscalibration, keep the epistemics honest.
- **Register stays formal.** Contractions, rhetorical fragments, and colloquialisms are out unless the venue's culture allows them.
- **Curly vs straight quotes / typography:** follow the venue template (LaTeX handles it); not a correctness issue here.

## 3. Academic-specific tells — remove these too

- **Citation dumping:** `[3–9]` on one undifferentiated sentence. Split by what each cluster actually contributed, or cut.
- **"To the best of our knowledge"** more than once, or used without a sweep behind it.
- **"In recent years, X has attracted increasing attention"** openers — replace with the concrete motivating fact.
- **"Note that" / "It should be noted"** tics — if it matters, say it; the flag adds nothing.
- **Empty roadmap paragraphs** ("The rest of this paper is organized as follows...") unless the venue expects them; if kept, one sentence, not a paragraph.
- **Results narration without interpretation** in Discussion ("As shown in Table 2, condition A was higher than B" and nothing more).
- **Self-labeling "novel"** more than once; novelty is shown by the positioning paragraph, not asserted.
- **Symmetric sentence rhythm** — every sentence 20–25 words with the same clause shape reads machine-made. Vary length with content: short sentences for claims, longer ones for qualifications.

## 4. Process

1. Scan the draft against §1 and §3; mark all instances.
2. Rewrite each, preserving meaning and the terminology rules.
3. Read-aloud test on introduction and abstract: anything that can't be said in one breath or lands on no content gets rewritten.
4. **Audit step:** ask "What in this text still reads as assembled boilerplate rather than an author's argument?" — answer honestly in 2–4 bullets, then fix those.
5. Report the changes at pattern level ("removed 11 significance-inflation phrases, split two citation dumps, recalibrated 3 hedges"), not line-by-line, unless asked.

## 5. Worked example (introduction-opening scale)

**Before:**
> In recent years, online misinformation has attracted increasing attention, playing a pivotal role in the evolving landscape of digital communication. Numerous studies have shown that corrections can reduce false beliefs, underscoring the importance of understanding correction mechanisms. However, it is important to note that the intricate interplay between correction timing and belief persistence remains underexplored, highlighting a crucial gap.

**After:**
> Corrections measurably reduce false beliefs: a fact-checking label lowered belief in flagged headlines in [X et al. 2021], and peer corrections cut the resharing of false posts in [Y et al. 2018]. These results come almost entirely from immediate-posttest designs. Whether a correction still holds a week later, when the claim is next encountered, has not been tested — although memory-based accounts predict the delay itself should determine what persists.

(The citations shown are placeholders for the pattern; in real text they must be sweep-verified per the citation-integrity rules — never invented.)
