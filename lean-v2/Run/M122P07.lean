import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_122_7 : CheckCore.checkPart 122 8 7 = true := by native_decide
