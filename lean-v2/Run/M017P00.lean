import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_17_0 : CheckCore.checkPart 17 1 0 = true := by native_decide
