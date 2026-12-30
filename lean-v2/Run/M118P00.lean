import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_118_0 : CheckCore.checkPart 118 4 0 = true := by native_decide
