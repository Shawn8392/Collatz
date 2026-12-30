import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_78_0 : CheckCore.checkPart 78 1 0 = true := by native_decide
