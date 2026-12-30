import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_49_0 : CheckCore.checkPart 49 1 0 = true := by native_decide
