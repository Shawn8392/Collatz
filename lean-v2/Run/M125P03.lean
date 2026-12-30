import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_125_3 : CheckCore.checkPart 125 8 3 = true := by native_decide
