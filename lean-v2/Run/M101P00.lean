import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_101_0 : CheckCore.checkPart 101 1 0 = true := by native_decide
