import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_125_0 : CheckCore.checkPart 125 8 0 = true := by native_decide
