import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_129_2 : CheckCore.checkPart 129 16 2 = true := by native_decide
