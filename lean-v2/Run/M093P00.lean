import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_93_0 : CheckCore.checkPart 93 1 0 = true := by native_decide
