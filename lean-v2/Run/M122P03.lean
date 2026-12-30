import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_122_3 : CheckCore.checkPart 122 8 3 = true := by native_decide
