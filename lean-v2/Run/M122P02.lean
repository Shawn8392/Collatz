import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_122_2 : CheckCore.checkPart 122 8 2 = true := by native_decide
