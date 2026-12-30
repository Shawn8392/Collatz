import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_85_0 : CheckCore.checkPart 85 1 0 = true := by native_decide
