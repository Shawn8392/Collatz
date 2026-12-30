import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_129_9 : CheckCore.checkPart 129 16 9 = true := by native_decide
