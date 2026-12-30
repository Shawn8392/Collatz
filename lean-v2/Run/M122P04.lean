import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_122_4 : CheckCore.checkPart 122 8 4 = true := by native_decide
