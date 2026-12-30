import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_108_0 : CheckCore.checkPart 108 1 0 = true := by native_decide
