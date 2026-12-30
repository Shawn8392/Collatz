import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_40_0 : CheckCore.checkPart 40 1 0 = true := by native_decide
