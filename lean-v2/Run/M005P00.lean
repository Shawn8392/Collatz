import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_5_0 : CheckCore.checkPart 5 1 0 = true := by native_decide
