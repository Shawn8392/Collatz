import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_118_1 : CheckCore.checkPart 118 4 1 = true := by native_decide
