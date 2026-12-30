import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_122_0 : CheckCore.checkPart 122 8 0 = true := by native_decide
