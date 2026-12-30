import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_118_2 : CheckCore.checkPart 118 4 2 = true := by native_decide
