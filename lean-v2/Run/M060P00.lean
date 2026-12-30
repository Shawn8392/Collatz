import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_60_0 : CheckCore.checkPart 60 1 0 = true := by native_decide
