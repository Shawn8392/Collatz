import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_123_3 : CheckCore.checkPart 123 8 3 = true := by native_decide
