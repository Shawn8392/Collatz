import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_56_0 : CheckCore.checkPart 56 1 0 = true := by native_decide
