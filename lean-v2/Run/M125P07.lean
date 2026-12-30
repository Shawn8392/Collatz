import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_125_7 : CheckCore.checkPart 125 8 7 = true := by native_decide
