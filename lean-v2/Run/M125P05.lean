import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_125_5 : CheckCore.checkPart 125 8 5 = true := by native_decide
