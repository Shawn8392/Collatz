import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_71_0 : CheckCore.checkPart 71 1 0 = true := by native_decide
