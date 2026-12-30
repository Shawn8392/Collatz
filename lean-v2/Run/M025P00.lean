import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_25_0 : CheckCore.checkPart 25 1 0 = true := by native_decide
