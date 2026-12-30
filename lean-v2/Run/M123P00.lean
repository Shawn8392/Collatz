import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_123_0 : CheckCore.checkPart 123 8 0 = true := by native_decide
