import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_72_0 : CheckCore.checkPart 72 1 0 = true := by native_decide
