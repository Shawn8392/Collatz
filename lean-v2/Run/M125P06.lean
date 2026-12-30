import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_125_6 : CheckCore.checkPart 125 8 6 = true := by native_decide
