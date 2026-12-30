import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_47_0 : CheckCore.checkPart 47 1 0 = true := by native_decide
