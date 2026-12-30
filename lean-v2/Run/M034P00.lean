import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_34_0 : CheckCore.checkPart 34 1 0 = true := by native_decide
