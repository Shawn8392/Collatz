import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_129_0 : CheckCore.checkPart 129 16 0 = true := by native_decide
