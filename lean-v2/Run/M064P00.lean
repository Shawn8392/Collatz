import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_64_0 : CheckCore.checkPart 64 1 0 = true := by native_decide
