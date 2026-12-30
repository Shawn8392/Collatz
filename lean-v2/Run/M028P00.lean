import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_28_0 : CheckCore.checkPart 28 1 0 = true := by native_decide
