import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_44_0 : CheckCore.checkPart 44 1 0 = true := by native_decide
