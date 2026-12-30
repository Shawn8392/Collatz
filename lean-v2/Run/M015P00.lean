import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_15_0 : CheckCore.checkPart 15 1 0 = true := by native_decide
