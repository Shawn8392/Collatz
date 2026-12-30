import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_83_0 : CheckCore.checkPart 83 1 0 = true := by native_decide
