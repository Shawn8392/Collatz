import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_37_0 : CheckCore.checkPart 37 1 0 = true := by native_decide
