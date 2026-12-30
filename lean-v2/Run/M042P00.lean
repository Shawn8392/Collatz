import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_42_0 : CheckCore.checkPart 42 1 0 = true := by native_decide
