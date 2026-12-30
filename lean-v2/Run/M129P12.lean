import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_129_12 : CheckCore.checkPart 129 16 12 = true := by native_decide
