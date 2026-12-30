import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_125_4 : CheckCore.checkPart 125 8 4 = true := by native_decide
