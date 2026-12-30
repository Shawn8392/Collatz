import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_102_0 : CheckCore.checkPart 102 1 0 = true := by native_decide
