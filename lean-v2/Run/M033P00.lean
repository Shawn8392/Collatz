import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_33_0 : CheckCore.checkPart 33 1 0 = true := by native_decide
