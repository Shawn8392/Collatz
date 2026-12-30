import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_10_0 : CheckCore.checkPart 10 1 0 = true := by native_decide
