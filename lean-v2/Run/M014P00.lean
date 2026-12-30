import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_14_0 : CheckCore.checkPart 14 1 0 = true := by native_decide
