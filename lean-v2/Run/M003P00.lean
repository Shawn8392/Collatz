import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_3_0 : CheckCore.checkPart 3 1 0 = true := by native_decide
