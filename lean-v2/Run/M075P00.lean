import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_75_0 : CheckCore.checkPart 75 1 0 = true := by native_decide
