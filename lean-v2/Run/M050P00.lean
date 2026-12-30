import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_50_0 : CheckCore.checkPart 50 1 0 = true := by native_decide
