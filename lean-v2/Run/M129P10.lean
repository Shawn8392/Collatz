import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_129_10 : CheckCore.checkPart 129 16 10 = true := by native_decide
