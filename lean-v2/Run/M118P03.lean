import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_118_3 : CheckCore.checkPart 118 4 3 = true := by native_decide
