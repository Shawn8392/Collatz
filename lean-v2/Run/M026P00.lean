import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_26_0 : CheckCore.checkPart 26 1 0 = true := by native_decide
