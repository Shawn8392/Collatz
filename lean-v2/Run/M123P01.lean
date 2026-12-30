import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_123_1 : CheckCore.checkPart 123 8 1 = true := by native_decide
