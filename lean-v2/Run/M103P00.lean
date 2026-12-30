import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_103_0 : CheckCore.checkPart 103 1 0 = true := by native_decide
