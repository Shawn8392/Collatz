import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_106_0 : CheckCore.checkPart 106 1 0 = true := by native_decide
