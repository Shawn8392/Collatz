import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_129_5 : CheckCore.checkPart 129 16 5 = true := by native_decide
