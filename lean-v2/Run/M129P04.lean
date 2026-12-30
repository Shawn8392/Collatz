import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_129_4 : CheckCore.checkPart 129 16 4 = true := by native_decide
