# audit3 status (agent m3-check) — 08:09 UTC, FINISHED

* Cross-check: all 444 points of two_rise3_table.json at the last poll (08:07, N = 70..3490) and all 113
  mr_points.json values agree with the independent engine indepM3; every witness verified by iteration
  (m3_crosscheck.json refreshed 08:07; runs/audit3_m3.log). Not yet checked: none of the present points.
* The table agent is still adding 1.01-grid points above 2542; indepM3 values for all of them up to N = 4482 are
  already in m3_crosscheck.json ("table": null, single-engine), so `python3 proof/audit3/summary3.py` compares new
  points at once. Off-grid points need `python3 proof/audit3/crosscheck3.py --workers 2 --idle 0`.
* Validation (lemma_test N <= 21, brute force N <= 37, mr_exact N = 27..300, variant builds) and the review of
  verify_cycles3.py (no defect found) are in REPORT.md. No audit3 job is running.
