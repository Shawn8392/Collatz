import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_100_0 : CheckCore.checkPart 100 1 0 = true := by native_decide
