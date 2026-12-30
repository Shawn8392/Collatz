import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_8_0 : CheckCore.checkPart 8 1 0 = true := by native_decide
