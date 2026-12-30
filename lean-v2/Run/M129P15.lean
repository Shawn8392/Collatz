import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_129_15 : CheckCore.checkPart 129 16 15 = true := by native_decide
