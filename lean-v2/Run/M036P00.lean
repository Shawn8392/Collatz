import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_36_0 : CheckCore.checkPart 36 1 0 = true := by native_decide
