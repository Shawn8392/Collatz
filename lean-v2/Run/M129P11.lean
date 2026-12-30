import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_129_11 : CheckCore.checkPart 129 16 11 = true := by native_decide
