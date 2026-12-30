import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_61_0 : CheckCore.checkPart 61 1 0 = true := by native_decide
