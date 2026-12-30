import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_35_0 : CheckCore.checkPart 35 1 0 = true := by native_decide
