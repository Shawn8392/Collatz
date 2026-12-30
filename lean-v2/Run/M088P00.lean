import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_88_0 : CheckCore.checkPart 88 1 0 = true := by native_decide
