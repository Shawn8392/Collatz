import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_16_0 : CheckCore.checkPart 16 1 0 = true := by native_decide
