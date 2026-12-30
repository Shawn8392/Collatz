import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_129_13 : CheckCore.checkPart 129 16 13 = true := by native_decide
