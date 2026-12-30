import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_122_6 : CheckCore.checkPart 122 8 6 = true := by native_decide
