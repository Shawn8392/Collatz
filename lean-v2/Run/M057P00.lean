import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_57_0 : CheckCore.checkPart 57 1 0 = true := by native_decide
