import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_95_0 : CheckCore.checkPart 95 1 0 = true := by native_decide
