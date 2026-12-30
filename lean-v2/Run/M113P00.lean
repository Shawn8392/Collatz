import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_113_0 : CheckCore.checkPart 113 1 0 = true := by native_decide
