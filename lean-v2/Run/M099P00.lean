import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_99_0 : CheckCore.checkPart 99 1 0 = true := by native_decide
