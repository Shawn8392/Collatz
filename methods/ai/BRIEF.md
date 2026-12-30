# Brief: AI-inspired methods round (24 Dec 2026)

Shawn asked: "keep exploring, try ideas even if they seem far fetched. Look into the methodologies that other AIs have used to solve difficult open problems and draw inspiration from there."

Scope: METHODS for the full Collatz conjecture, not an attempt to prove it. Each agent tests one family of AI-inspired methods and reports what it can and cannot do. Cheap computational tests are encouraged; claims of proof are not.

## Read first (all in /mnt/project-files/collatz/methods/)
- ai/AI_METHODS.md: the survey this round builds on.
- deep/DEEP_DIVE.md: the current state. Key facts:
  - **Entropy frontier.** Every proved "for every point" theorem in the two-base family has a zero-entropy bad set. Full Collatz has h+ = 0.950 bits per step.
  - **Counting wall.** Collatz holds if and only if, for infinitely many x, fewer than x^0.84 numbers n ≤ x have orbits that never drop below 2^71 (Krasikov–Lagarias Thm 6.1 plus Barina's verification). Averaging methods cannot supply that power saving.
  - **Test problems** (all implied by Collatz):
    - (a) 3n+1 orbits avoiding {4,7,13} mod 16 terminate, i.e. T-orbits avoiding {1,4,7,13} mod 16 (h+ = 0.1436). [Corrected 24 Dec; the T-statement avoiding {4,7,13} has h+ = 0.3256.]
    - (b) No T-orbit has a parity word made only of the blocks 101 and 100 (h+ = 0.164). Reduced form: the G-map u -> 9u/8 (8 | u), (3u+36)/8 (u ≡ 4 mod 8) has no infinite chain of positive integers. See deep/frontier.md §5.
    - (c) YAH Conjecture 4.14: T avoiding {5,7} mod 8 (h+ = 0.321).
    - The SAT toy "T avoiding {1,7,13} mod 16" has h+ = 0.157.
- deep/frontier.md (h+ computations: deep/frontier/hplus.py), deep/ranking.md (matrix-interpretation SAT search: deep/ranking/mi_search.py and outputs), deep/automatic.md, deep/theorem/complexity_theorem.md.

## Rules
- Write your report to /mnt/project-files/collatz/methods/ai/<name>.md and scripts with their outputs to /mnt/project-files/collatz/methods/ai/<name>/. Write a first version of the .md within your first 20 minutes and update it as you go (an earlier round lost agents to a usage cut-off).
- /mnt/project-files is a network mount: use trailing slashes on its paths, never search the whole folder, and re-read a file about ten seconds after writing it.
- Keep every shell command under 9 minutes (use timeouts). Background processes do not survive, so run long jobs in chunks. The machine has a few CPU cores and no GPU.
- Evidence tags: [proved] (proof given), [checked] (numerics in a saved script), [ref] (published source opened), [pre] (preprint opened), [mem] (from memory, not opened). Open every source you cite, or tag it [mem].
- Verdict categories: ALIVE (could plausibly cross the entropy frontier), PARTIAL (proves something real, zero-entropy only), REFORMULATION, DEAD.
- Always calibrate: run the same test on a zero-entropy control, where the answer is known, so a negative result is not just a weak search.
- Be adversarial with your own results. Report failures plainly.
- Report format: Verdict (2–3 sentences) / What was tried / Results table / What it would take to work / Sources.
