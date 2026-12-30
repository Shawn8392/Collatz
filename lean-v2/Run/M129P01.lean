import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_129_1 : CheckCore.checkPart 129 16 1 = true := by native_decide
