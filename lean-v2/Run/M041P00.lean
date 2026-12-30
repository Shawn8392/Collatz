import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_41_0 : CheckCore.checkPart 41 1 0 = true := by native_decide
