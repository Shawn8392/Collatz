import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_107_0 : CheckCore.checkPart 107 1 0 = true := by native_decide
