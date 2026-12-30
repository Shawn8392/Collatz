import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_129_8 : CheckCore.checkPart 129 16 8 = true := by native_decide
