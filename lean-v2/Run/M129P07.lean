import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_129_7 : CheckCore.checkPart 129 16 7 = true := by native_decide
