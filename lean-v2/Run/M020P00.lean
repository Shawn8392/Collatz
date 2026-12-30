import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_20_0 : CheckCore.checkPart 20 1 0 = true := by native_decide
