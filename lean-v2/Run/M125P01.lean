import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_125_1 : CheckCore.checkPart 125 8 1 = true := by native_decide
