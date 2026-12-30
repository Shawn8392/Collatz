import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_125_2 : CheckCore.checkPart 125 8 2 = true := by native_decide
