import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_129_3 : CheckCore.checkPart 129 16 3 = true := by native_decide
