import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_120_3 : CheckCore.checkPart 120 4 3 = true := by native_decide
