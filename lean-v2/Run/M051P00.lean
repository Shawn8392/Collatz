import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_51_0 : CheckCore.checkPart 51 1 0 = true := by native_decide
