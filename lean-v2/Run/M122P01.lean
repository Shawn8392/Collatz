import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_122_1 : CheckCore.checkPart 122 8 1 = true := by native_decide
