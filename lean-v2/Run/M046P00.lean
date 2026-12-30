import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_46_0 : CheckCore.checkPart 46 1 0 = true := by native_decide
