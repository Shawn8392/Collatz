import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_62_0 : CheckCore.checkPart 62 1 0 = true := by native_decide
