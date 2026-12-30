import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_120_1 : CheckCore.checkPart 120 4 1 = true := by native_decide
