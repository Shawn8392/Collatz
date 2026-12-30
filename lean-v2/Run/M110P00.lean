import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_110_0 : CheckCore.checkPart 110 1 0 = true := by native_decide
