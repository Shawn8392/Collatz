import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_129_6 : CheckCore.checkPart 129 16 6 = true := by native_decide
