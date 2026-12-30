import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_32_0 : CheckCore.checkPart 32 1 0 = true := by native_decide
