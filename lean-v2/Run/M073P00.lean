import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_73_0 : CheckCore.checkPart 73 1 0 = true := by native_decide
