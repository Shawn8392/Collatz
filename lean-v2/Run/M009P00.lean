import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_9_0 : CheckCore.checkPart 9 1 0 = true := by native_decide
