# Brief for method-scouting agents (Collatz, full conjecture)

Goal: find SOLUTION METHODOLOGIES for the full Collatz conjecture (every positive integer reaches 1: no nontrivial cycles AND no divergent orbits). Do NOT try to prove anything or run long computations. We want a catalogue of candidate methods, including creative and non-intuitive ones, each judged honestly.

Read first (skim): /mnt/project-files/collatz/notes/approaches.md (existing skeptical map; do not just repeat it), /mnt/project-files/collatz/notes/baby_collatz.md.

Known obstructions every method must be tested against ("barrier checklist"):
B1 Measure/density: statements true for almost all 2-adic integers or residue classes also hold for odd-denominator rationals, which have other cycles (-1, -5, -17 for 3n+1; rational cycles). A proof must use positivity/size of integers.
B2 Generalisation: the method must fail for 5n+1 (divergent-looking orbits, cycles 13, 17) and for 3n-1 (three cycles), and must not apply to Conway-type maps in general (undecidable; Kurtz-Simon Pi^0_2-complete).
B3 Cycles need transcendence-type input (Tao 2011 blog): separation of 2^a and 3^b. Divergence needs something else entirely.
B4 Finite-state ranking functions cannot exist (positive-entropy family of growing patterns; h+ = 0.95 bits/step).
B5 "Almost all -> all" gap: one exceptional orbit has density zero.

For EACH method give: (1) idea in 3-6 sentences; (2) closest existing work with a real citation (author, venue, year, arXiv id or URL you actually opened); (3) what it would need to prove (the key lemma); (4) which barriers it passes/fails and why; (5) a first concrete, cheap test (an experiment or sanity check, laptop scale) that would kill or support it; (6) rating: plausibility 1-5, novelty 1-5.
Tags: [ref] refereed, [pre] preprint/unrefereed, [mem] from memory not re-checked. Use WebSearch/WebFetch to verify citations; prefer refereed and authoritative sources (arXiv, journals, Lagarias's annotated bibliographies arXiv math/0309224, math/0608208, Tao's blog). Never invent citations; if unsure, tag [mem] or drop it. Be skeptical: many online "proofs" are wrong; say so.

Aim for 6-10 methods in your family, at least 3 of them genuinely unconventional. Write your output as Markdown to the file named in your task (max ~2,500 words). Final message: a 150-word summary plus your top 2 picks.

File rules: /mnt/project-files is a network mount; write only your own file, use a trailing slash on directory paths, never search the whole folder, re-read your file ~10 s after writing it. Keep scratch work in /tmp. Network: arxiv.org is reachable directly; other sites via WebFetch/WebSearch.
