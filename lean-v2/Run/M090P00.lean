import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_90_0 : CheckCore.checkPart 90 1 0 = true := by native_decide
