# Deep-dive brief (Collatz full conjecture, 23 Dec 2026)

You are deep-diving ONE method from /mnt/project-files/collatz/methods/SYNTHESIS.md. Shawn asked to "dive deeper into the most novel and most promising full-conjecture ideas". Scope: develop and stress-test the METHOD. Proving small lemmas ABOUT the method (reductions, equivalences, non-existence theorems, feasibility of a sub-theorem) is in scope. Claiming a proof of Collatz is not.

Read first: SYNTHESIS.md; the family-file section for your method (path in your task); /mnt/project-files/collatz/notes/baby_collatz.md (H-map, YAH 4.14, entropies); skim notes/approaches.md sections 1, 5, 7.

## Required verdict (pick one, justify)
- ALIVE: survives; state the single next lemma precisely, and why it is not equivalent to Collatz itself.
- PARTIAL: cannot reach the full conjecture but yields a provable weaker theorem; state it precisely, with a proof or a proof sketch and its gaps.
- REFORMULATION: equivalent to Collatz (or to a known open problem) with no new leverage; show the equivalence.
- DEAD: provably cannot work; give the argument.

## The entropy frontier (hypothesis from the lead; test it against your method)
For a Collatz-type map, let h+ be the entropy (bits/step) of the set of 2-adic itineraries that never stop and grow. Data: YAH's proved mod-8 cases have h+ = 0 (or no growing component); open: YAH 4.14 (0.321), 4.13 (0.359), 4.11/4.12 (~0.70), full Collatz (0.950). Mahler's Z-number problem is, by Mahler's reduction, "the M-orbit of g, M(g) = ceil(3g/2), never hits 3 mod 4" = parity word avoids "11", entropy log2(golden ratio) = 0.694, open. Flatto-Lagarias-Pollington's for-all-xi theorem (interval length < 1/p) appears to be a zero-entropy case (at most one branch per step). Hypothesis: no pointwise ("every integer / every point") theorem is known for any member of this two-base family whose avoidance set has positive entropy. A method is promising for the full conjecture only if it can, at least in principle, prove such a positive-entropy statement. Say explicitly whether yours can, and on which smallest test case.

## Evidence rules
- Cite only sources you actually opened (author, venue, year, arXiv id/URL); tag [ref] refereed, [pre] preprint, [mem] from memory not re-checked. Never invent citations. Prefer arXiv, journals, Lagarias's bibliographies (arXiv math/0309224, math/0608208), Tao's blog.
- Every numerical claim must come from a script you SAVE in /mnt/project-files/collatz/methods/deep/<your name>/ together with its output (.txt). Keep runs under ~10 minutes each; the machine has a few cores and no GPU.
- Mark which statements you proved, which you checked numerically, and which are heuristic.

## Output
Write /mnt/project-files/collatz/methods/deep/<your name>.md (max ~2,000 words): Verdict (2-3 sentences) | Precise formulation | What was proved / checked (with script names) | Frontier assessment | Best next step | Sources opened. Final message: 120-word summary + verdict.

## File rules
/mnt/project-files is a network mount: write only your own files, use trailing slashes on directory paths, never search the whole folder, re-read your .md ~10 s after writing it. Scratch work in /tmp. arxiv.org is reachable with curl; other sites via WebFetch/WebSearch (shared rate limits: be economical).
