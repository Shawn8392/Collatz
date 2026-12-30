import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_112_0 : CheckCore.checkPart 112 1 0 = true := by native_decide
