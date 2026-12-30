import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_105_0 : CheckCore.checkPart 105 1 0 = true := by native_decide
