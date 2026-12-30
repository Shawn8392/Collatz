import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_94_0 : CheckCore.checkPart 94 1 0 = true := by native_decide
