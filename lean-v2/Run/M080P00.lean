import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_80_0 : CheckCore.checkPart 80 1 0 = true := by native_decide
