import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_84_0 : CheckCore.checkPart 84 1 0 = true := by native_decide
