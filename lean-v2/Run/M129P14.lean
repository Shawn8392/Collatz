import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_129_14 : CheckCore.checkPart 129 16 14 = true := by native_decide
