import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_92_0 : CheckCore.checkPart 92 1 0 = true := by native_decide
