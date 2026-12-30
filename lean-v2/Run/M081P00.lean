import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_81_0 : CheckCore.checkPart 81 1 0 = true := by native_decide
