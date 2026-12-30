import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_117_0 : CheckCore.checkPart 117 1 0 = true := by native_decide
