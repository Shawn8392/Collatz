import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_21_0 : CheckCore.checkPart 21 1 0 = true := by native_decide
