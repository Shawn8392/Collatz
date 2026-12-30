import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_30_0 : CheckCore.checkPart 30 1 0 = true := by native_decide
