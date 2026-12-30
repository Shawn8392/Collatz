import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_122_5 : CheckCore.checkPart 122 8 5 = true := by native_decide
