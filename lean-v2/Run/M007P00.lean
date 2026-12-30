import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_7_0 : CheckCore.checkPart 7 1 0 = true := by native_decide
