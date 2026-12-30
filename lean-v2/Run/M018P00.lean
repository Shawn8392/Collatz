import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_18_0 : CheckCore.checkPart 18 1 0 = true := by native_decide
