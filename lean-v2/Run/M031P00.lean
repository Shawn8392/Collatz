import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_31_0 : CheckCore.checkPart 31 1 0 = true := by native_decide
