import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_6_0 : CheckCore.checkPart 6 1 0 = true := by native_decide
